import pytest
import ai_engine
from ai_engine import CellState, Coordinate, start_of_alignment


BLACK = CellState.BLACK
WHITE = CellState.WHITE
EMPTY = CellState.EMPTY


def create_empty_grid():
    return [[EMPTY for _ in range(19)] for _ in range(19)]


@pytest.mark.parametrize(
    "next_state, expected",
    [
        (EMPTY, (-1, False)),
        (WHITE, (-1, True)),
    ],
)
def test_next_cell_is_empty_or_opponent(next_state, expected):
    grid = create_empty_grid()
    starting_cell = Coordinate(9, 9)
    direction = (0, 1)

    grid[9][11] = next_state

    assert start_of_alignment(
        grid, starting_cell, direction, BLACK
    ) == expected


def test_next_cell_is_out_of_bounds():
    grid = create_empty_grid()
    starting_cell = Coordinate(9, 17)
    direction = (0, 1)

    assert start_of_alignment(
        grid, starting_cell, direction, BLACK
    ) == (-1, True)


def test_opposite_cell_is_empty():
    grid = create_empty_grid()
    starting_cell = Coordinate(9, 9)
    direction = (0, 1)

    grid[9][11] = BLACK

    assert start_of_alignment(
        grid, starting_cell, direction, BLACK
    ) == (1, False)


def test_opposite_cell_is_opponent():
    grid = create_empty_grid()
    starting_cell = Coordinate(9, 9)
    direction = (0, 1)

    grid[9][11] = BLACK
    grid[9][8] = WHITE

    assert start_of_alignment(
        grid, starting_cell, direction, BLACK
    ) == (1, True)


def test_opposite_cell_is_out_of_bounds():
    grid = create_empty_grid()
    starting_cell = Coordinate(9, 0)
    direction = (0, 1)

    grid[9][2] = BLACK

    assert start_of_alignment(
        grid, starting_cell, direction, BLACK
    ) == (1, True)


def test_both_directions_contain_player_stones():
    grid = create_empty_grid()
    starting_cell = Coordinate(9, 9)
    direction = (0, 1)

    grid[9][11] = BLACK
    grid[9][8] = BLACK

    assert start_of_alignment(
        grid, starting_cell, direction, BLACK
    ) == (0, True)


def test_empty_cell_conversion():
    grid = create_empty_grid()

    state = ai_engine.get_cell_state(grid, 9, 9)

    print("EMPTY:", EMPTY, type(EMPTY))
    print("state:", state, type(state))
    print("state == EMPTY:", state == EMPTY)