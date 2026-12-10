from ai_engine import (
    HeuristicWeights,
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
        len(cells),
        broken,
        free,
        True
    )


def create_empty_grid():
    return [[EMPTY for _ in range(19)] for _ in range(19)]


def make_player_situation():
    return PlayerSituation([], 0, 0, 0)


def get_coordinates(cells):
    return [(cell.row, cell.column) for cell in cells]


def create_weights() -> HeuristicWeights:
    weights = HeuristicWeights(*([0] * 13))

    weights.three_blocked_stones = 10
    weights.three_half_blocked_stones = 20
    weights.three_open_stones = 30

    weights.four_blocked_stones = 40
    weights.four_half_blocked_stones = 50
    weights.four_open_stones = 60

    weights.five_open_stones = 70

    return weights


def create_alignment(
    number_of_stones: int,
    broken: bool = False,
    free: int = 0
) -> Alignment:

    cells = [
        Coordinate(9, column)
        for column in range(number_of_stones)
    ]

    return Alignment(cells, number_of_stones, broken, free, True)
