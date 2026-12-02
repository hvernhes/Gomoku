from ai_engine import (
    CellState,
    Alignment,
    Coordinate,
    PlayerSituation
)


BLACK = CellState.BLACK
WHITE = CellState.WHITE
EMPTY = CellState.EMPTY


def make_alignment(cells, broken=False, free=2):
    return Alignment(
        [Coordinate(row, column) for row, column in cells],
        broken,
        free,
    )


def create_empty_grid():
    return [[EMPTY for _ in range(19)] for _ in range(19)]


def make_player_situation():
    return PlayerSituation([], 0, 0, 0)


def get_coordinates(cells):
    return [(cell.row, cell.column) for cell in cells]
