import pygame
from board_constants import (
    STAR_POINTS,
    STAR_RADIUS
)
from board_constants import (
    EMPTY,
    LINE_COLOR,
    NUMBER_OF_CELLS,
    STONE_RADIUS
)
from src.game.Board import Board
from src.game.Cell import Cell
from src.helpers.computation import intersection_to_pixel
from src.helpers.ui_helpers import get_stone_color
from window_constants import (
    BOARD_MARGIN,
    CELL_SIZE,
    FORBIDDEN_COLOR,
    FORBIDDEN_RADIUS,
    LAST_MOVE_COLOR,
    LAST_MOVE_RADIUS,
    DIM_COLOR,
    PLAYGROUND_COLOR,
    PLAYGROUND_SIZE,
    WINNING_COLOR,
    WINNING_WIDTH
)

_dim_surface = None     # created on first use, then kept


def _draw_stars(
        screen: pygame.Surface
) -> None:

    for row, col in STAR_POINTS:
        pygame.draw.circle(
            screen,
            LINE_COLOR,
            intersection_to_pixel(row, col),
            STAR_RADIUS
        )


def _draw_forbidden_cells(
        screen: pygame.Surface,
        forbidden: list[tuple[int, int]]
) -> None:

    for row, col in forbidden:
        pygame.draw.circle(
            screen,
            FORBIDDEN_COLOR,
            intersection_to_pixel(row, col),
            FORBIDDEN_RADIUS
        )


def _draw_grid(
        screen: pygame.Surface,
        forbidden: list[tuple[int, int]]
) -> None:

    last = BOARD_MARGIN + (NUMBER_OF_CELLS - 1) * CELL_SIZE

    for i in range(NUMBER_OF_CELLS):
        offset = BOARD_MARGIN + i * CELL_SIZE
        pygame.draw.line(
            screen,
            LINE_COLOR,
            (BOARD_MARGIN, offset),
            (last, offset)
        )
        pygame.draw.line(
            screen,
            LINE_COLOR,
            (offset, BOARD_MARGIN),
            (offset, last)
        )

    _draw_stars(screen)
    _draw_forbidden_cells(screen, forbidden)


def draw_stone(
        screen: pygame.Surface,
        row: int,
        col: int,
        player: int
) -> None:

    center = intersection_to_pixel(row, col)
    color = get_stone_color(player)

    pygame.draw.circle(screen, color, center, STONE_RADIUS)
    pygame.draw.circle(screen, LINE_COLOR, center, STONE_RADIUS, 1)


def _draw_stones(
        screen: pygame.Surface,
        board: Board
) -> None:

    for row in range(NUMBER_OF_CELLS):
        for col in range(NUMBER_OF_CELLS):
            player = board.get_cell_state(Cell(row, col))
            if player != EMPTY:
                draw_stone(screen, row, col, player)


def _draw_last_move(
        screen: pygame.Surface,
        board: Board
) -> None:
    """Red dot on the stone played last (by either player). Read from the
    history on every frame, so it follows an undo by itself."""

    if not board.history:
        return

    row, col, _ = board.history[-1]
    pygame.draw.circle(
        screen,
        LAST_MOVE_COLOR,
        intersection_to_pixel(row, col),
        LAST_MOVE_RADIUS
    )


def _draw_winning_stones(
        screen: pygame.Surface,
        winning: list[tuple[int, int]]
) -> None:
    """A ring around each stone of the winning line(s)."""

    for row, col in winning:
        pygame.draw.circle(
            screen,
            WINNING_COLOR,
            intersection_to_pixel(row, col),
            STONE_RADIUS + WINNING_WIDTH,
            WINNING_WIDTH
        )


def _dim_board(
        screen: pygame.Surface
) -> None:
    """A light grey veil over the board (game over)."""

    global _dim_surface

    if _dim_surface is None:
        _dim_surface = pygame.Surface(
            (PLAYGROUND_SIZE, PLAYGROUND_SIZE),
            pygame.SRCALPHA
        )
        _dim_surface.fill(DIM_COLOR)

    screen.blit(_dim_surface, (0, 0))


def draw_board(
        screen: pygame.Surface,
        board: Board,
        forbidden: list[tuple[int, int]],
        winning: list[tuple[int, int]] | None = None,
        dimmed: bool = False
) -> None:
    """The winning rings and the last-move dot are drawn after the veil, so
    they keep their full colour on a dimmed board."""

    screen.fill(PLAYGROUND_COLOR, (0, 0, PLAYGROUND_SIZE, PLAYGROUND_SIZE))

    _draw_grid(screen, forbidden)
    _draw_stones(screen, board)
    if dimmed:
        _dim_board(screen)
    _draw_winning_stones(screen, winning or [])
    _draw_last_move(screen, board)


def draw_ghost(
        screen: pygame.Surface,
        ghost: pygame.Surface,
        row: int,
        col: int
) -> None:

    x, y = intersection_to_pixel(row, col)
    screen.blit(ghost, (x - STONE_RADIUS, y - STONE_RADIUS))
