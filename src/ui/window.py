import pygame
from board_constants import EMPTY
from src.game.Board import Board
from src.game.Cell import Cell
from src.helpers.computation import (
    compute_winning_cells,
    pixel_to_intersection
)
from src.ui.board_drawing import (
    draw_board,
    draw_ghost
)
from src.ui.panel import draw_panel
from src.ui.UILayout import UILayout


def draw_all_window(
        screen: pygame.Surface,
        board: Board,
        fonts: dict[str, pygame.font.Font],
        result: str | int | None,
        forbidden: list[tuple[int, int]],
        ghosts: dict[str | int, pygame.Surface],
        layout: UILayout,
        ai_player: int | None,
        ai_times: list[float],
        thinking: bool,
        depth: int,
        hint: tuple[int, int] | None,
        hint_time: float | None,
        time_left: float | None = None
) -> None:

    # The winning line, when the game was won by an alignment (not by
    # captures, not a draw).
    winning = (
        compute_winning_cells(board, result)
        if result is not None and result != "draw"
        else []
    )
    draw_board(screen, board, forbidden, winning, dimmed=result is not None)

    if hint is not None and result is None:
        draw_ghost(screen, ghosts["GREEN"], *hint)

    if result is None and not thinking:
        hovered = pixel_to_intersection(*pygame.mouse.get_pos())

        if hovered is not None:
            cell = Cell(*hovered)

            if board.get_cell_state(cell) == EMPTY:
                ghost = (
                    ghosts["RED"]
                    if hovered in forbidden
                    else ghosts[board.current_player]
                )

                draw_ghost(screen, ghost, *hovered)

    draw_panel(
        screen,
        fonts,
        board,
        result,
        layout,
        ai_player,
        ai_times,
        thinking,
        depth,
        hint_time,
        time_left
    )
