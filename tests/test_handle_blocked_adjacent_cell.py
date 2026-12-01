from ai_engine import (
    CellState,
    Coordinate,
    handle_blocked_adjacent_cell,
)


BLACK = CellState.BLACK
WHITE = CellState.WHITE
EMPTY = CellState.EMPTY


def create_empty_grid():
    return [[EMPTY for _ in range(19)] for _ in range(19)]


def test_first_end_is_marked_as_blocked():
    grid = create_empty_grid()

    grid[9][6] = BLACK
    grid[9][7] = BLACK
    grid[9][8] = BLACK

    result = handle_blocked_adjacent_cell(
        [],
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
    )

    assert len(result) == 1
    assert result[0].free == 1


def test_does_not_add_alignment_with_less_than_three_stones():
    grid = create_empty_grid()

    grid[9][8] = BLACK
    grid[9][9] = BLACK

    result = handle_blocked_adjacent_cell(
        [],
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
    )

    assert len(result) == 0


def test_does_not_add_duplicate_alignment():
    grid = create_empty_grid()

    grid[9][6] = BLACK
    grid[9][7] = BLACK
    grid[9][8] = BLACK

    alignments = []

    alignments = handle_blocked_adjacent_cell(
        alignments,
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
    )

    alignments = handle_blocked_adjacent_cell(
        alignments,
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
    )

    assert len(alignments) == 1
