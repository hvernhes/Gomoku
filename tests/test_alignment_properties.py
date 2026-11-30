import ai_engine


def create_grid() -> list[list[int]]:
    return [[0 for _ in range(19)] for _ in range(19)]


def get_coordinates(cells: list[ai_engine.Coordinate]) -> list[tuple[int, int]]:
    return [(cell.row, cell.column) for cell in cells]


def test_contiguous_alignment():
    grid = create_grid()

    grid[9][9] = 1
    grid[9][10] = 1
    grid[9][11] = 1

    cells, empty, second_blocked_end = ai_engine.get_alignment_properties(
        grid,
        ai_engine.Coordinate(9, 9),
        (0, 1),
        ai_engine.CellState.BLACK,
        ai_engine.CellState.WHITE
    )

    assert get_coordinates(cells) == [(9, 9), (9, 10), (9, 11)]
    assert empty is False
    assert second_blocked_end is False


def test_alignment_blocked_by_opponent():
    grid = create_grid()

    grid[9][9] = 1
    grid[9][10] = 1
    grid[9][11] = 2

    cells, empty, second_blocked_end = ai_engine.get_alignment_properties(
        grid,
        ai_engine.Coordinate(9, 9),
        (0, 1),
        ai_engine.CellState.BLACK,
        ai_engine.CellState.WHITE
    )

    assert get_coordinates(cells) == [(9, 9), (9, 10)]
    assert empty is False
    assert second_blocked_end is True


def test_alignment_with_one_gap():
    grid = create_grid()

    grid[9][9] = 1
    grid[9][10] = 1
    grid[9][12] = 1

    cells, empty, second_blocked_end = ai_engine.get_alignment_properties(
        grid,
        ai_engine.Coordinate(9, 9),
        (0, 1),
        ai_engine.CellState.BLACK,
        ai_engine.CellState.WHITE
    )

    assert get_coordinates(cells) == [(9, 9), (9, 10), (9, 12)]
    assert empty is True
    assert second_blocked_end is False


def test_alignment_reaches_board_edge():
    grid = create_grid()

    grid[9][16] = 1
    grid[9][17] = 1
    grid[9][18] = 1

    cells, empty, second_blocked_end = ai_engine.get_alignment_properties(
        grid,
        ai_engine.Coordinate(9, 16),
        (0, 1),
        ai_engine.CellState.BLACK,
        ai_engine.CellState.WHITE
    )

    assert get_coordinates(cells) == [(9, 16), (9, 17), (9, 18)]
    assert empty is False
    assert second_blocked_end is True
