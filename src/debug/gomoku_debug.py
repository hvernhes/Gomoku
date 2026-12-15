"""Visual debug tool: what the real search of the game does with a position.

Usage, from the repository root (virtual environment activated, module built):

    python3 -m src.debug.gomoku_debug [game_log]

See README.md in this folder. In short: an analysis board where you load a game
log (or start empty), move through the game, and press A to ask the real
Searcher (the one of the game, with the settings of gomoku.conf) for its
analysis of the displayed position. The board shows the candidate cells (green
border), the moves that were sent to the search with the score it returned for
each of them, the best move (gold ring), the candidates that were not sent
(grey dot) and the illegal ones (red cross).
"""
import math
import re
import sys
from dataclasses import dataclass, field

import pygame

import ai_engine

from board_constants import (
    BLACK,
    STONE_RADIUS,
    WHITE
)
from src.debug.recorder import (
    NO_TOP_K,
    WIN_SCORE,
    Analysis,
    analyse,
    expected_line
)
from src.game.Board import Board
from src.game.Cell import Cell
from src.helpers.computation import (
    compute_forbidden,
    compute_result,
    intersection_to_pixel,
    pixel_to_intersection
)
from src.helpers.config import load_config
from src.helpers.ui_helpers import (
    get_player_name,
    get_stone_color
)
from src.ui.board_drawing import draw_board
from window_constants import (
    CELL_SIZE,
    FPS,
    PANEL_COLOR,
    PLAYGROUND_SIZE,
    TEXT_COLOR
)

DEBUG_PANEL_WIDTH = 440
MAX_DEPTH = 12
MAX_RADIUS = 3
LISTED_MOVES = 12

MOVE_LINE = re.compile(r"^\d+\s+(?:Black|White)\s+\((\d+), (\d+)\)")

CANDIDATE_COLOR = (60, 200, 90)
CHOSEN_COLOR = (255, 200, 0)
HOVER_COLOR = (255, 255, 255)
ILLEGAL_COLOR = (220, 50, 50)
NOT_SENT_COLOR = (150, 150, 155)
LAST_MOVE_COLOR = (230, 60, 60)
ERROR_COLOR = (255, 120, 120)
DIM_TEXT_COLOR = (170, 170, 175)
ROW_COLOR = (80, 80, 90)
BOUND_PREFIX = {True: "", False: "<"}


@dataclass
class DebugState:
    moves: list[tuple[int, int]]
    ply: int
    config: ai_engine.Config
    depth: int
    radius: int
    exact: bool = False
    use_top_k: bool = True
    board: Board = field(default_factory=Board)
    forbidden: list[tuple[int, int]] = field(default_factory=list)
    result: str | int | None = None
    analyses: dict = field(default_factory=dict)
    message: str = ""
    candidates: list[tuple[int, int]] = field(default_factory=list)
    illegal: set = field(default_factory=set)
    # The expected line shown on the board: (first move, moves of the line).
    line: tuple | None = None


def top_k_of(
        state: DebugState
) -> tuple[int, int, int]:
    """The limit of moves per node of the game (gomoku.conf), or no limit."""

    if not state.use_top_k:
        return NO_TOP_K
    config = state.config

    return (config.top_k_start, config.top_k_step, config.top_k_floor)


def load_log_moves(
        path: str
) -> list[tuple[int, int]]:
    """Moves of a game log, in order. Stops at the first illegal move, so the
    result can always be replayed."""

    moves = []
    with open(path, encoding="utf-8") as log_file:
        for line in log_file:
            match = MOVE_LINE.match(line)
            if match:
                moves.append((int(match.group(1)), int(match.group(2))))

    board = Board()
    for number, (row, col) in enumerate(moves):
        try:
            board.play(Cell(row, col))
        except ValueError:
            return moves[:number]

    return moves


def replay(
        moves: list[tuple[int, int]],
        ply: int
) -> Board:

    board = Board()
    for row, col in moves[:ply]:
        board.play(Cell(row, col))

    return board


def refresh(
        state: DebugState
) -> None:
    """Rebuild the displayed position, its candidate cells and the illegal
    ones. Done when the position or the radius changes, never at every frame
    (the double-three test is expensive)."""

    state.board = replay(state.moves, state.ply)
    state.result = compute_result(state.board)
    state.forbidden = (
        [] if state.result is not None else compute_forbidden(state.board)
    )
    state.line = None
    if state.result is not None:
        state.candidates = []
        state.illegal = set()
        return
    state.candidates = [
        tuple(cell)
        for cell in ai_engine.candidate_cells(state.board._core, state.radius)
    ]
    state.illegal = {
        cell for cell in state.candidates
        if not state.board.is_legal(Cell(*cell))
    }


def analysis_key(
        state: DebugState
) -> tuple:

    return (
        tuple(state.moves[:state.ply]),
        state.depth,
        state.radius,
        state.exact,
        state.use_top_k
    )


def current_analysis(
        state: DebugState
) -> Analysis | None:

    return state.analyses.get(analysis_key(state))


def run_analysis(
        state: DebugState
) -> None:

    if state.result is not None:
        state.message = "The game is over: nothing to analyse."
        return

    key = analysis_key(state)
    if key in state.analyses:
        return

    try:
        state.analyses[key] = analyse(
            state.board,
            state.config.weights,
            state.depth,
            state.radius,
            top_k_of(state),
            state.exact
        )
        state.message = ""
    except Exception as error:  # the tool must not crash on a search error
        state.message = f"Analysis failed: {type(error).__name__}: {error}"


def run_line(
        state: DebugState,
        hovered: tuple[int, int] | None
) -> None:
    """Ask the Searcher for the line of play after the hovered scored move (or
    after the best move)."""

    analysis = current_analysis(state)
    if analysis is None:
        state.message = "Analyse the position first (A)."
        return
    tried = {move.cell for move in analysis.moves}
    first = hovered if hovered in tried else analysis.best
    if first is None:
        return
    try:
        state.line = (first, expected_line(
            state.board,
            state.config.weights,
            state.depth,
            state.radius,
            top_k_of(state),
            first
        ))
        state.message = ""
    except Exception as error:
        state.message = f"Line failed: {type(error).__name__}: {error}"


def plies_to_the_end(
        score: float,
        depth: int
) -> int:
    """Moves (plies) until the game ends in a score of a win or a loss. The
    search gives WIN_SCORE + the levels it had left when it saw the end, so a
    win after n plies from the analysed position is worth
    WIN_SCORE + depth - n."""

    return depth - (int(abs(score)) - WIN_SCORE)


def score_text(
        score: float,
        depth: int
) -> str:
    """Full score, for the panel: "WIN 3" is a forced win in 3 plies."""

    if abs(score) >= WIN_SCORE:
        kind = "WIN" if score > 0 else "LOSS"
        return f"{kind} {plies_to_the_end(score, depth)}"

    return f"{score:.0f}"


def short_score(
        score: float,
        depth: int
) -> str:
    """Compact score, short enough to fit in a cell of the board: "W3" is a
    forced win in 3 plies, "L3" a forced loss in 3 plies."""

    if abs(score) >= WIN_SCORE:
        kind = "W" if score > 0 else "L"
        return f"{kind}{plies_to_the_end(score, depth)}"
    if abs(score) >= 1000:
        return f"{score / 1000:.1f}k"

    return f"{score:.0f}"


def heat_color(
        t: float
) -> tuple[int, int, int]:
    """Red (t = 0, worst) to green (t = 1, best)."""

    return (int(200 - 140 * t), int(60 + 130 * t), int(60 + 20 * t))


def dim(
        color: tuple[int, int, int]
) -> tuple[int, int, int]:
    """Paler color, for scores that are only bounds."""

    return tuple(int(c * 0.55 + 70 * 0.45) for c in color)


def ranked_moves(
        analysis: Analysis
) -> list[tuple]:
    """The moves sent to the search, best score first, each with a color
    position t in [0, 1] that depends on the gap to the best score
    (logarithmic: equal scores share a color, a gap of 10 points is visible,
    a gap of 1000 is deep red)."""

    items = sorted(analysis.moves, key=lambda move: -move.score)
    if not items:
        return []
    best = items[0].score

    ranked = []
    for move in items:
        gap = best - move.score
        t = 1.0 if gap < 1 else max(0.0, 1 - math.log10(gap) / 3.5)
        ranked.append((move, t))

    return ranked


def draw_text(
        screen: pygame.Surface,
        font: pygame.font.Font,
        text: str,
        position: tuple[int, int],
        color: tuple[int, int, int] = TEXT_COLOR,
        center: bool = False
) -> None:

    label = font.render(text, True, color)
    rect = label.get_rect()
    if center:
        rect.center = position
    else:
        rect.topleft = position
    screen.blit(label, rect)


def draw_overlay(
        screen: pygame.Surface,
        fonts: dict[str, pygame.font.Font],
        state: DebugState,
        analysis: Analysis | None,
        hovered: tuple[int, int] | None
) -> None:

    board = state.board

    if board.history:
        row, col, _ = board.history[-1]
        pygame.draw.circle(
            screen, LAST_MOVE_COLOR, intersection_to_pixel(row, col), 5
        )

    if state.result is not None:
        return

    # Green border: every candidate cell around the stones.
    for row, col in state.candidates:
        rect = pygame.Rect(0, 0, CELL_SIZE - 8, CELL_SIZE - 8)
        rect.center = intersection_to_pixel(row, col)
        pygame.draw.rect(screen, CANDIDATE_COLOR, rect, 3)

    if analysis is None:
        return

    # Candidates that are not scored: illegal (red cross) or not sent to the
    # search because it only takes the first moves of the order (grey dot).
    for cell in analysis.illegal:
        x, y = intersection_to_pixel(*cell)
        pygame.draw.line(screen, ILLEGAL_COLOR, (x - 8, y - 8),
                         (x + 8, y + 8), 3)
        pygame.draw.line(screen, ILLEGAL_COLOR, (x - 8, y + 8),
                         (x + 8, y - 8), 3)
    for move in analysis.not_sent:
        pygame.draw.circle(screen, NOT_SENT_COLOR,
                           intersection_to_pixel(*move.cell), 6)

    # Score of every move sent to the search, colored by the gap to the best.
    ranked = ranked_moves(analysis)
    by_cell = {}
    for move, t in ranked:
        by_cell[move.cell] = move
        color = heat_color(t) if move.exact else dim(heat_color(t))
        center = intersection_to_pixel(*move.cell)
        pygame.draw.circle(screen, color, center, STONE_RADIUS - 3)
        draw_text(screen, fonts["cell"], short_score(move.score, analysis.depth),
                  center, (20, 20, 20), center=True)

    if analysis.best is not None:
        pygame.draw.circle(screen, CHOSEN_COLOR,
                           intersection_to_pixel(*analysis.best),
                           STONE_RADIUS + 4, 4)

    if hovered in by_cell or hovered in {m.cell for m in analysis.not_sent}:
        pygame.draw.circle(screen, HOVER_COLOR,
                           intersection_to_pixel(*hovered),
                           STONE_RADIUS + 8, 2)

    # The line of play asked with L, numbered like the moves of the game.
    if state.line is not None:
        player = board.current_player
        for number, (row, col) in enumerate(state.line[1], start=state.ply + 1):
            center = intersection_to_pixel(row, col)
            pygame.draw.circle(screen, get_stone_color(player), center,
                               STONE_RADIUS - 2)
            pygame.draw.circle(screen, HOVER_COLOR, center,
                               STONE_RADIUS - 2, 2)
            text_color = (240, 240, 240) if player == BLACK else (20, 20, 20)
            draw_text(screen, fonts["cell"], str(number), center,
                      text_color, center=True)
            player = WHITE if player == BLACK else BLACK


def top_k_text(
        top_k: tuple[int, int, int]
) -> str:

    if top_k == NO_TOP_K:
        return "off (every legal candidate)"

    return f"{top_k[0]}:{top_k[1]}:{top_k[2]}"


def draw_panel(
        screen: pygame.Surface,
        fonts: dict[str, pygame.font.Font],
        state: DebugState,
        analysis: Analysis | None,
        hovered: tuple[int, int] | None
) -> None:

    screen.fill(PANEL_COLOR,
                (PLAYGROUND_SIZE, 0, DEBUG_PANEL_WIDTH, PLAYGROUND_SIZE))
    x = PLAYGROUND_SIZE + 16
    y = 12
    line = 21
    # Short lines: the panel is narrow (about 50 characters).
    keys = (
        "left / right: previous / next move",
        "shift + left / right: back / forward 2 moves",
        "home / end: first / last move",
        "A: analyse   E: exact scores   T: top-K on/off",
        "+ / -: depth   R: candidate radius",
        "L: line of play after the hovered / best move",
        "click: play a move here   backspace: go back",
        "green border: candidate   red cross: illegal",
        "grey dot: not sent (beyond the limit)",
        "gold ring: chosen   pale score: bound   Q: quit",
    )
    keys_top = PLAYGROUND_SIZE - len(keys) * line - 8

    def write(text, color=TEXT_COLOR, font="small", gap=line):
        nonlocal y
        draw_text(screen, fonts[font], text, (x, y), color)
        y += gap

    board = state.board
    write("GOMOKU DEBUG", font="normal", gap=30)
    write(f"Move {state.ply} / {len(state.moves)}")
    if state.result is None:
        write(f"To play: {get_player_name(board.current_player)}")
    else:
        write(f"Game over: {state.result}", ERROR_COLOR)
    write(f"Captures: Black {board.captures[BLACK]}, "
          f"White {board.captures[WHITE]}")
    write(f"Depth {state.depth}   Radius {state.radius}   "
          f"Top-K {top_k_text(top_k_of(state))}")
    mode = ("exact scores: each move searched again" if state.exact
            else "the search of the game")
    write(f"Weights: gomoku.conf   ({mode})", DIM_TEXT_COLOR, gap=line + 8)

    if analysis is None:
        write("Press A to analyse this position.", DIM_TEXT_COLOR)
    else:
        rate = analysis.evaluations / max(analysis.seconds, 1e-9)
        write(f"Time {analysis.seconds:.2f} s   Nodes {analysis.nodes}")
        write(f"Evaluations {analysis.evaluations} ({rate:.0f}/s)")
        legal = len(analysis.moves) + len(analysis.not_sent)
        write(f"Candidates {len(analysis.candidates)}: {legal} legal, "
              f"{len(analysis.illegal)} illegal")
        limit = analysis.limit if analysis.limit else "no limit"
        write(f"Sent to the search: {len(analysis.moves)} of {legal} "
              f"(limit {limit})")
        if not analysis.follows_the_order:
            write("The search did not follow the order of the moves!",
                  ERROR_COLOR)
        if analysis.exact_scores:
            write(f"Exact scores: {analysis.exact_seconds:.2f} s",
                  DIM_TEXT_COLOR)
        y += 6
        draw_moves(screen, fonts, state, analysis, hovered, x, y, keys_top,
                   line)

    if state.message:
        draw_text(screen, fonts["small"], state.message,
                  (x, keys_top - line - 4), ERROR_COLOR)

    y = keys_top
    for text in keys:
        write(text, DIM_TEXT_COLOR)


def draw_moves(
        screen: pygame.Surface,
        fonts: dict[str, pygame.font.Font],
        state: DebugState,
        analysis: Analysis,
        hovered: tuple[int, int] | None,
        x: int,
        y: int,
        keys_top: int,
        line: int
) -> None:
    """The moves sent to the search, best score first, and the line asked
    with L."""

    def write(text, color=TEXT_COLOR, font="small", gap=line):
        nonlocal y
        draw_text(screen, fonts[font], text, (x, y), color)
        y += gap

    ranked = ranked_moves(analysis)
    if not ranked:
        write("No move was sent to the search.", DIM_TEXT_COLOR)
        return
    write("Moves sent to the search, best first", font="normal", gap=26)
    write("'<': only a bound, value <= shown (E: exact scores).",
          DIM_TEXT_COLOR, gap=line)
    write("WIN n: forced win in n plies.  order #n: rank before search.",
          DIM_TEXT_COLOR, gap=line + 4)
    max_rows = max(3, min(LISTED_MOVES, (keys_top - y - 90) // line))
    for rank, (move, _) in enumerate(ranked[:max_rows], start=1):
        if move.cell == hovered:
            pygame.draw.rect(screen, ROW_COLOR,
                             (x - 6, y - 2, DEBUG_PANEL_WIDTH - 20, line))
        text = BOUND_PREFIX[move.exact] + score_text(move.score, analysis.depth)
        mark = "*" if move.cell == analysis.best else " "
        write(f"{mark}{rank:2d}. ({move.cell[0]:2d},{move.cell[1]:2d}) "
              f"{text:>8}    order #{move.order_rank} "
              f"(sort score {move.order_score})")
    if len(ranked) > max_rows:
        write(f"... and {len(ranked) - max_rows} more", DIM_TEXT_COLOR)

    y += 4
    by_cell = {move.cell: move for move in analysis.moves}
    not_sent = {move.cell: move for move in analysis.not_sent}
    if hovered in by_cell:
        move = by_cell[hovered]
        write(f"({hovered[0]},{hovered[1]}): sent to the search, order "
              f"#{move.order_rank}, score {BOUND_PREFIX[move.exact]}"
              f"{score_text(move.score, analysis.depth)}")
    elif hovered in not_sent:
        move = not_sent[hovered]
        write(f"({hovered[0]},{hovered[1]}): NOT sent, order "
              f"#{move.order_rank} (the limit is {analysis.limit})")
    elif hovered in analysis.illegal:
        write(f"({hovered[0]},{hovered[1]}): illegal (double-three)")
    if state.line is not None:
        first, cells = state.line
        write(f"Line after ({first[0]},{first[1]}), asked to the search:",
              DIM_TEXT_COLOR)
        # The panel is narrow: five moves per row.
        for start in range(0, len(cells), 5):
            write("  " + " ".join(f"({row},{col})"
                                  for row, col in cells[start:start + 5]),
                  DIM_TEXT_COLOR)


def render(
        screen: pygame.Surface,
        fonts: dict[str, pygame.font.Font],
        state: DebugState,
        hovered: tuple[int, int] | None
) -> None:

    analysis = current_analysis(state)
    draw_board(screen, state.board, state.forbidden)
    draw_overlay(screen, fonts, state, analysis, hovered)
    draw_panel(screen, fonts, state, analysis, hovered)
    pygame.display.flip()


def go_to(
        state: DebugState,
        ply: int
) -> None:

    state.ply = max(0, min(len(state.moves), ply))
    state.message = ""
    refresh(state)


def handle_key(
        state: DebugState,
        key: int
) -> str | None:
    """Apply a key. Returns "quit", "analyse", "line" or None."""

    if key in (pygame.K_q, pygame.K_ESCAPE):
        return "quit"
    # Shift moves by two plies: one full turn (one move of each player).
    step = 2 if pygame.key.get_mods() & pygame.KMOD_SHIFT else 1
    if key == pygame.K_BACKSPACE:
        go_to(state, state.ply - 1)
    elif key == pygame.K_LEFT:
        go_to(state, state.ply - step)
    elif key == pygame.K_RIGHT:
        go_to(state, state.ply + step)
    elif key == pygame.K_HOME:
        go_to(state, 0)
    elif key == pygame.K_END:
        go_to(state, len(state.moves))
    elif key == pygame.K_e:
        state.exact = not state.exact
        state.line = None
    elif key == pygame.K_t:
        state.use_top_k = not state.use_top_k
        state.line = None
    elif key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
        state.depth = min(MAX_DEPTH, state.depth + 1)
        state.line = None
    elif key in (pygame.K_MINUS, pygame.K_KP_MINUS):
        state.depth = max(1, state.depth - 1)
        state.line = None
    elif key == pygame.K_r:
        state.radius = state.radius % MAX_RADIUS + 1
        refresh(state)
    elif key == pygame.K_a:
        return "analyse"
    elif key == pygame.K_l:
        return "line"

    return None


def handle_click(
        state: DebugState,
        pos: tuple[int, int]
) -> None:
    """Play a move on the displayed position (the following moves of the loaded
    game are dropped)."""

    intersection = pixel_to_intersection(*pos)
    if intersection is None or state.result is not None:
        return
    if state.board.is_legal(Cell(*intersection)):
        state.moves = state.moves[:state.ply] + [intersection]
        go_to(state, state.ply + 1)


def main() -> None:

    moves = []
    if len(sys.argv) > 2:
        print("usage: python3 -m src.debug.gomoku_debug [game_log]")
        sys.exit(2)
    config = load_config()
    if len(sys.argv) == 2:
        moves = load_log_moves(sys.argv[1])

    pygame.init()
    try:
        screen = pygame.display.set_mode(
            (PLAYGROUND_SIZE + DEBUG_PANEL_WIDTH, PLAYGROUND_SIZE)
        )
        pygame.display.set_caption("GOMOKU DEBUG")
        fonts = {
            "normal": pygame.font.Font(None, 28),
            "small": pygame.font.Font(None, 21),
            "cell": pygame.font.Font(None, 19),
        }
        clock = pygame.time.Clock()

        state = DebugState(
            moves=moves,
            ply=len(moves),
            config=config,
            depth=min(MAX_DEPTH, config.depth),
            radius=config.candidate_radius
        )
        refresh(state)

        running = True
        while running:
            request = None
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    action = handle_key(state, event.key)
                    if action == "quit":
                        running = False
                    elif action in ("analyse", "line"):
                        request = action
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        handle_click(state, event.pos)
            if not running:
                break

            hovered = pixel_to_intersection(*pygame.mouse.get_pos())
            render(screen, fonts, state, hovered)

            if request is not None:
                # The window freezes during the search: say it first.
                state.message = "Analysing..."
                render(screen, fonts, state, hovered)
                state.message = ""
                if request == "analyse":
                    run_analysis(state)
                else:
                    run_line(state, hovered)

            clock.tick(FPS)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
