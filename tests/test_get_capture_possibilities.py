import pytest
from ai_engine import (
    CellState,
    Coordinate,
    get_capture_possibilities,
)


BLACK = CellState.BLACK
WHITE = CellState.WHITE
EMPTY = CellState.EMPTY


def create_empty_grid():
    return [[EMPTY for _ in range(19)] for _ in range(19)]


@pytest.mark.parametrize(
    "direction, sign",
    [
        ((0, 1), 1),
        ((0, 1), -1),
        ((1, 0), 1),
        ((1, 0), -1),
        ((1, 1), 1),
        ((1, 1), -1),
        ((1, -1), 1),
        ((1, -1), -1),
    ],
)
def test_get_capture_possibilities_in_all_directions(direction, sign):
    grid = create_empty_grid()
    row, column = 9, 9

    grid[row][column] = BLACK

    for i in range(1, 3):
        grid[
            row + i * sign * direction[0]
        ][
            column + i * sign * direction[1]
        ] = WHITE

    result = get_capture_possibilities(
        grid,
        Coordinate(row, column),
        CellState.BLACK,
    )

    assert result == 1


def test_get_capture_possibilities_returns_zero_on_empty_grid():
    grid = create_empty_grid()
    row, column = 9, 9

    result = get_capture_possibilities(
        grid,
        Coordinate(row, column),
        CellState.BLACK,
    )

    assert result == 0


@pytest.mark.parametrize("wrong_index", [1, 2])
def test_get_capture_possibilities_requires_two_opponent_stones(wrong_index):
    grid = create_empty_grid()
    row, column = 9, 9
    direction = (0, 1)

    grid[row][column] = BLACK

    for i in range(1, 3):
        grid[row][column + i] = WHITE

    # Une des deux pierres adverses est remplacée par une pierre du joueur.
    grid[
        row + wrong_index * direction[0]
    ][
        column + wrong_index * direction[1]
    ] = BLACK

    result = get_capture_possibilities(
        grid,
        Coordinate(row, column),
        CellState.BLACK,
    )

    assert result == 0


@pytest.mark.parametrize("blocking_player", [BLACK, WHITE])
def test_get_capture_possibilities_requires_empty_third_cell(blocking_player):
    grid = create_empty_grid()
    row, column = 9, 9

    grid[row][column] = BLACK
    grid[row][column + 1] = WHITE
    grid[row][column + 2] = WHITE
    grid[row][column + 3] = blocking_player

    result = get_capture_possibilities(
        grid,
        Coordinate(row, column),
        CellState.BLACK,
    )

    assert result == 0


def test_get_capture_possibilities_counts_multiple_directions():
    grid = create_empty_grid()
    row, column = 9, 9

    grid[row][column] = BLACK

    # Capture horizontale
    grid[row][column + 1] = WHITE
    grid[row][column + 2] = WHITE

    # Capture verticale
    grid[row + 1][column] = WHITE
    grid[row + 2][column] = WHITE

    result = get_capture_possibilities(
        grid,
        Coordinate(row, column),
        CellState.BLACK,
    )

    assert result == 2


def test_get_capture_possibilities_ignores_out_of_bounds_directions():
    grid = create_empty_grid()

    result = get_capture_possibilities(
        grid,
        Coordinate(0, 0),
        CellState.BLACK,
    )

    assert result == 0
