from ai_engine import (
    CellState,
    Coordinate,
    get_alignment,
)

BLACK = CellState.BLACK
WHITE = CellState.WHITE
EMPTY = CellState.EMPTY


def create_empty_grid():
    return [[EMPTY for _ in range(19)] for _ in range(19)]


def test_returns_empty_list_when_no_alignment_exists():
    grid = create_empty_grid()

    result = get_alignment(
        grid,
        Coordinate(9, 9),
        BLACK,
    )

    assert result == []


def test_finds_horizontal_alignment():
    grid = create_empty_grid()

    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    result = get_alignment(
        grid,
        Coordinate(9, 9),
        BLACK,
    )

    assert len(result) == 1
    assert len(result[0].cells) >= 3


def test_finds_vertical_alignment():
    grid = create_empty_grid()

    grid[9][9] = BLACK
    grid[10][9] = BLACK
    grid[11][9] = BLACK

    result = get_alignment(
        grid,
        Coordinate(9, 9),
        BLACK,
    )

    assert len(result) == 1
    assert len(result[0].cells) >= 3


def test_finds_diagonal_alignment():
    grid = create_empty_grid()

    grid[9][9] = BLACK
    grid[10][10] = BLACK
    grid[11][11] = BLACK

    result = get_alignment(
        grid,
        Coordinate(9, 9),
        BLACK,
    )

    assert len(result) == 1
    assert len(result[0].cells) >= 3


def test_finds_other_diagonal_alignment():
    grid = create_empty_grid()

    grid[9][9] = BLACK
    grid[10][8] = BLACK
    grid[11][7] = BLACK

    result = get_alignment(
        grid,
        Coordinate(9, 9),
        BLACK,
    )

    assert len(result) == 1
    assert len(result[0].cells) >= 3


def test_does_not_find_opponent_alignment():
    grid = create_empty_grid()

    grid[9][9] = WHITE
    grid[9][10] = WHITE
    grid[9][11] = WHITE

    result = get_alignment(
        grid,
        Coordinate(9, 9),
        BLACK,
    )

    assert result == []


def test_does_not_duplicate_same_alignment():
    grid = create_empty_grid()

    grid[9][8] = BLACK
    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    result = get_alignment(
        grid,
        Coordinate(9, 8),
        BLACK,
    )

    # Le même alignement ne doit pas être ajouté plusieurs fois.
    assert len(result) == 1


def test_finds_multiple_alignments_on_different_axes():
    grid = create_empty_grid()

    # Alignement horizontal.
    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    # Alignement vertical.
    grid[10][9] = BLACK
    grid[11][9] = BLACK

    result = get_alignment(
        grid,
        Coordinate(9, 9),
        BLACK,
    )

    assert len(result) == 2


def test_ignores_alignments_below_three_stones():
    grid = create_empty_grid()

    grid[9][9] = BLACK
    grid[9][10] = BLACK

    result = get_alignment(
        grid,
        Coordinate(9, 9),
        BLACK,
    )

    assert result == []
