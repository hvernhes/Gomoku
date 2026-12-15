from board_constants import (
    ALIGN_TO_WIN,
    AXES,
    CAPTURES_TO_WIN,
    EMPTY,
    NUMBER_OF_CELLS
)
from window_constants import (
    CELL_SIZE,
    BOARD_MARGIN,
    SNAP_DISTANCE
)
from src.game.Cell import Cell


def intersection_to_pixel(
        row: int,
        col: int
) -> int:
    """Position en pixels (x, y) d'une intersection (ligne, colonne)."""

    return BOARD_MARGIN + col * CELL_SIZE, BOARD_MARGIN + row * CELL_SIZE


def pixel_to_intersection(
        x: int,
        y: int
) -> tuple[int, int]:
    """Intersection (ligne, colonne) sous le point (x, y), ou None si le
    point est hors du plateau ou trop loin de toute intersection."""

    # Intersection la plus proche (division entiere : pas de cas limite).
    col = (x - BOARD_MARGIN + CELL_SIZE // 2) // CELL_SIZE
    row = (y - BOARD_MARGIN + CELL_SIZE // 2) // CELL_SIZE
    if not (0 <= row < NUMBER_OF_CELLS and 0 <= col < NUMBER_OF_CELLS):
        return None

    center_x, center_y = intersection_to_pixel(row, col)
    if (x - center_x) ** 2 + (y - center_y) ** 2 > SNAP_DISTANCE ** 2:
        return None

    return row, col


def compute_forbidden(board):
    """Intersections libres interdites au joueur courant (double-three).
    Calcule une fois par coup, pas a chaque image : c'est couteux."""

    return [(row, col)
            for row in range(NUMBER_OF_CELLS)
            for col in range(NUMBER_OF_CELLS)
            if (
                board.get_cell_state(Cell(row, col)) == EMPTY
                and not board.is_legal(Cell(row, col))
            )]


def compute_winning_cells(board, winner):
    """Stones of the lines of ALIGN_TO_WIN or more of `winner`, to highlight
    at the end of the game. Empty if he won by captures instead. The lines
    are searched on the whole board: with the endgame capture rule the five
    may not have been made by the last move."""

    if board.captures[winner] >= CAPTURES_TO_WIN:
        return []

    grid = board.to_lists()
    cells = set()

    for row in range(NUMBER_OF_CELLS):
        for col in range(NUMBER_OF_CELLS):
            if grid[row][col] != winner:
                continue
            for d_row, d_col in AXES:
                before_row, before_col = row - d_row, col - d_col
                if (
                    0 <= before_row < NUMBER_OF_CELLS
                    and 0 <= before_col < NUMBER_OF_CELLS
                    and grid[before_row][before_col] == winner
                ):
                    continue    # not the start of the line
                line = []
                r, c = row, col
                while (
                    0 <= r < NUMBER_OF_CELLS
                    and 0 <= c < NUMBER_OF_CELLS
                    and grid[r][c] == winner
                ):
                    line.append((r, c))
                    r, c = r + d_row, c + d_col
                if len(line) >= ALIGN_TO_WIN:
                    cells.update(line)

    return sorted(cells)


def compute_result(board):
    """BLACK, WHITE, DRAW (plateau plein) ou None si la partie continue."""

    winner = board.winner()
    if winner is not None:
        return winner
    if board.is_full():
        return "draw"

    return None
