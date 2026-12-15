import math
import pygame
from board_constants import (
    CAPTURES_TO_WIN,
    BLACK,
    WHITE
)
from src.game.Board import Board
from src.helpers.ui_helpers import (
    get_level_name,
    get_player_name,
    get_stone_color
)
from src.ui.button import draw_button
from src.ui.UILayout import UILayout
from window_constants import (
    CLOCK_LOW_COLOR,
    CLOCK_LOW_SECONDS,
    PLAYGROUND_SIZE,
    PANEL_COLOR,
    PANEL_MARGIN,
    PANEL_WIDTH,
    SELECTED_COLOR,
    TEXT_COLOR
)


def _draw_undo_button(
        screen: pygame.Surface,
        font: pygame.font.Font,
        undo_panel_button: pygame.Rect
) -> None:

    draw_button(
        screen,
        font,
        undo_panel_button,
        "Undo"
    )


def _draw_player_to_play(
        screen: pygame.Surface,
        font: pygame.font.Font,
        board: Board,
        result: str | int | None,
        thinking: bool,
        x: int
) -> None:

    if result is None:
        center = (x + 12, 145)
        pygame.draw.circle(
            screen,
            get_stone_color(board.current_player),
            center,
            12
        )
        pygame.draw.circle(screen, TEXT_COLOR, center, 12, 1)
        if thinking:
            text = "AI thinking..."
        else:
            text = f"{get_player_name(board.current_player)} to play"
        label = font.render(text, True, TEXT_COLOR)
        screen.blit(label, label.get_rect(midleft=(x + 32, 145)))
        return

    # Game over: the result in a card, where "... to play" was.
    card = pygame.Rect(x, 120, PANEL_WIDTH - PANEL_MARGIN * 2, 50)
    pygame.draw.rect(screen, SELECTED_COLOR, card, border_radius=8)
    text = "Draw" if result == "draw" else f"{get_player_name(result)} wins"
    label = font.render(text, True, TEXT_COLOR)
    screen.blit(label, label.get_rect(center=card.center))


def _draw_time_left(
        screen: pygame.Surface,
        font: pygame.font.Font,
        time_left: float,
        x: int
) -> None:
    """Blitz countdown under "... to play": whole seconds, rounded up (the
    move is still in time while it shows 1), red when little time is left."""

    color = CLOCK_LOW_COLOR if time_left <= CLOCK_LOW_SECONDS else TEXT_COLOR
    label = font.render(
        f"Time left: {math.ceil(time_left)} s", True, color
    )
    screen.blit(label, (x, 175))


def _draw_captures(
        screen: pygame.Surface,
        fonts: dict[str, pygame.font.Font],
        board: Board,
        x: int
) -> None:

    title = fonts["normal"].render("Captures", True, TEXT_COLOR)
    screen.blit(title, (x, 210))
    for i, player in enumerate((BLACK, WHITE)):
        line = (
            f"{get_player_name(player)}: \
                {board.captures[player]} / {CAPTURES_TO_WIN}"
        )
        label = fonts["small"].render(line, True, TEXT_COLOR)
        screen.blit(label, (x, 245 + 30 * i))


def _draw_ai_time(
        screen: pygame.Surface,
        fonts: dict[str, pygame.font.Font],
        ai_times: list[float],
        x: int
) -> None:
    """Temps de reflexion de l'IA : dernier coup et moyenne (le sujet exige
    une moyenne inferieure a 0,5 s)."""

    title = fonts["normal"].render("AI time", True, TEXT_COLOR)
    screen.blit(title, (x, 330))

    if ai_times:
        last = f"Last: {ai_times[-1]:.2f} s"
        average = f"Average: {sum(ai_times) / len(ai_times):.2f} s"
    else:
        last = "Last: -"
        average = "Average: -"
    moves = f"Moves: {len(ai_times)}"

    for i, line in enumerate((last, average, moves)):
        label = fonts["small"].render(line, True, TEXT_COLOR)
        screen.blit(label, (x, 365 + 30 * i))


def _draw_game_info(
        screen: pygame.Surface,
        fonts: dict[str, pygame.font.Font],
        ai_player: int | None,
        depth: int,
        x: int,
        y: int
) -> None:
    """Mode of the game and, against the AI, its colour, level and depth."""

    title = fonts["normal"].render("Game", True, TEXT_COLOR)
    screen.blit(title, (x, y))

    if ai_player is None:
        lines = ["Mode: hotseat"]
    else:
        lines = [
            "Mode: vs AI",
            f"AI plays: {get_player_name(ai_player)}",
            f"Level: {get_level_name(depth)}",
            f"Depth: {depth}"
        ]

    for i, line in enumerate(lines):
        label = fonts["small"].render(line, True, TEXT_COLOR)
        screen.blit(label, (x, y + 35 + 30 * i))


def draw_panel(
        screen: pygame.Surface,
        fonts: dict[str, pygame.font.Font],
        board: Board,
        result: str | int | None,
        layout: UILayout,
        ai_player: int | None,
        ai_times: list[float],
        thinking: bool,
        depth: int,
        hint_time: float | None,
        time_left: float | None = None
) -> None:

    screen.fill(
        PANEL_COLOR,
        (PLAYGROUND_SIZE, 0, PANEL_WIDTH, PLAYGROUND_SIZE)
    )

    x = PLAYGROUND_SIZE + PANEL_MARGIN
    _draw_undo_button(screen, fonts["normal"], layout.undo_panel_button)
    draw_button(screen, fonts["normal"], layout.panel_menu_button, "Menu")
    # The same button asks for a hint during the game and restarts it at the
    # end.
    draw_button(
        screen,
        fonts["normal"],
        layout.action_panel_button,
        "Hint" if result is None else "Restart"
    )
    if hint_time is not None and result is None:
        label = fonts["small"].render(
            f"Last hint: {hint_time:.2f} s", True, TEXT_COLOR
        )
        screen.blit(
            label,
            (x, layout.action_panel_button.top - 30)
        )
    _draw_player_to_play(screen, fonts["normal"], board, result, thinking, x)
    if time_left is not None:
        _draw_time_left(screen, fonts["small"], time_left, x)
    _draw_captures(screen, fonts, board, x)
    if ai_player is not None:
        _draw_ai_time(screen, fonts, ai_times, x)
    # Below the AI time block, or in its place in hotseat.
    _draw_game_info(
        screen,
        fonts,
        ai_player,
        depth,
        x,
        470 if ai_player is not None else 330
    )
