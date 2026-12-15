"""Log of a game, written in one go from board.history.

Used to study a game afterwards. A write error is ignored: the game must never
crash because of the log.
"""
import os
from datetime import datetime

from board_constants import (
    BLACK,
    WHITE
)
from src.game.Board import Board
from src.helpers.computation import compute_result
from src.helpers.utils import opponent_of

PLAYER_NAMES = {BLACK: "Black", WHITE: "White"}

# logs/ folder at the root of the repository (ignored by git).
LOG_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__)
    ))),
    "logs"
)


def new_log_path(
        directory: str = LOG_DIR
) -> str:
    """Path of the file of the game that starts."""

    stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    return os.path.join(directory, f"game_{stamp}.log")


def save_game_log(
        path: str,
        board: Board,
        ai_player: int | None,
        ai_times: list[float],
        depth: int | None = None,
        profile_log: list[dict] | None = None,
        opening: str | None = None,
        blitz_seconds: float | None = None,
        timed_out: int | None = None
) -> None:
    """Write the game as it is (the file is overwritten): moves, captures,
    the result if there is one, the final board, the AI times and, if there
    is one, the profile of the opponent before each AI move. `opening`
    (e.g. "pro (pro_3)") is written in the header; the moves of the opening
    are the first moves of the list. In blitz, `blitz_seconds` (the limit per
    move) is written in the header, and `timed_out` (the colour that ran out
    of time) gives the result when the board has no winner. Does nothing if
    no move has been played."""

    if not board.history:
        return

    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as log_file:
            log_file.write(
                _format_game(
                    board, ai_player, ai_times, depth, profile_log, opening,
                    blitz_seconds, timed_out
                )
            )
    except OSError:
        pass


def _format_game(
        board: Board,
        ai_player: int | None,
        ai_times: list[float],
        depth: int | None,
        profile_log: list[dict] | None = None,
        opening: str | None = None,
        blitz_seconds: float | None = None,
        timed_out: int | None = None
) -> str:

    if ai_player is None:
        mode = "hotseat"
    else:
        mode = f"human vs AI, AI plays {PLAYER_NAMES[ai_player]}"
        if depth is not None:
            mode += f", depth {depth}"
    if opening:
        mode += f", opening: {opening}"
    if blitz_seconds is not None:
        mode += f", blitz {blitz_seconds:g} s"

    lines = [
        f"Game log - saved {datetime.now():%Y-%m-%d %H:%M:%S}"
        f" - mode: {mode}",
        "Coordinates are (row, col), from 0 to 18.",
        ""
    ]

    # history does not keep the player of each move, and a captured stone is
    # no longer on the grid: the alternation is rebuilt from the last mover
    # (the one who is not to play).
    total = len(board.history)
    last_mover = opponent_of(board.current_player)
    captured_by = {BLACK: 0, WHITE: 0}
    for number, (row, col, captured) in enumerate(board.history, start=1):
        if (total - number) % 2 == 0:
            player = last_mover
        else:
            player = opponent_of(last_mover)
        name = PLAYER_NAMES[player]
        line = f"{number:<4}{name:<7}({row}, {col})"
        if captured:
            captured_by[player] += len(captured)
            # Sorted: the order in board.history depends on the direction of
            # the capture, and the log must be readable and predictable.
            pairs = " ".join(
                f"({cell.row}, {cell.column})"
                for cell in sorted(
                    captured,
                    key=lambda cell: (cell.row, cell.column)
                )
            )
            line += f"  captured {pairs}  [{name}: {captured_by[player]}]"
        lines.append(line)

    lines.append("")
    result = compute_result(board)
    if result is None and timed_out is not None:
        lines.append(
            f"Result: {PLAYER_NAMES[opponent_of(timed_out)]} wins on time"
            f" ({PLAYER_NAMES[timed_out]} ran out of time)"
        )
    elif result is None:
        lines.append("Result: game not finished")
    elif result == "draw":
        lines.append("Result: Draw")
    else:
        lines.append(f"Result: {PLAYER_NAMES[result]} wins")
    lines.append(
        f"Captures: Black {board.captures[BLACK]},"
        f" White {board.captures[WHITE]}"
    )
    if ai_times:
        # After an Undo, the list may hold the time of an undone move.
        lines.append(
            "AI times (s): "
            + ", ".join(f"{t:.2f}" for t in ai_times)
            + f"  ({len(ai_times)} moves,"
            f" average {sum(ai_times) / len(ai_times):.2f},"
            f" max {max(ai_times):.2f})"
        )
    if profile_log:
        # No line of this section starts with a move number and a colour:
        # the tools that read the logs only look at those lines.
        lines.append(
            "Opponent profile before each AI move"
            " (captures taken / opportunities of the window):"
        )
        for entry in profile_log:
            lines.append(
                f"  move {entry['move']}:"
                f" {entry['taken']}/{entry['opportunities']},"
                f" rate {entry['rate']:.2f},"
                f" factor {entry['factor']:.2f},"
                f" stone_capture {entry['stone_capture']}"
            )
    lines.append("")
    lines.append("Final board (X = Black, O = White):")
    lines.append(str(board))

    return "\n".join(lines) + "\n"
