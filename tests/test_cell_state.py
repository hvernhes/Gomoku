import pytest
import ai_engine
from ai_engine import CellState


BLACK = CellState.BLACK
WHITE = CellState.WHITE
EMPTY = CellState.EMPTY


def create_empty_grid():
    return [[EMPTY for _ in range(19)] for _ in range(19)]


@pytest.fixture
def grid() -> list[list[int]]:
    """Create a 19x19 board with a few known values."""
    board = [[0 for _ in range(19)] for _ in range(19)]

    board[0][0] = 1
    board[0][18] = 2
    board[18][0] = 2
    board[18][18] = 1
    board[9][9] = 1

    return board


@pytest.mark.parametrize(
    "row, column, expected",
    [
        (0, 0, 1),       # Top-left corner
        (0, 18, 2),      # Top-right corner
        (18, 0, 2),      # Bottom-left corner
        (18, 18, 1),     # Bottom-right corner
        (9, 9, 1),       # Center
        (5, 5, 0),       # Empty cell
    ],
)
def test_valid_coordinates(grid, row, column, expected):
    assert ai_engine.get_cell_state(grid, row, column) == expected


@pytest.mark.parametrize(
    "row, column",
    [
        (-1, 0),     # Negative row
        (0, -1),     # Negative column
        (-1, -1),    # Both negative
        (19, 0),     # Row outside the board
        (0, 19),     # Column outside the board
        (19, 19),    # Both outside the board
    ],
)
def test_out_of_bounds_coordinates(grid, row, column):
    assert ai_engine.get_cell_state(grid, row, column) is None


def test_empty_grid():
    assert ai_engine.get_cell_state([], 0, 0) is None


def test_empty_row():
    grid = [[]]

    assert ai_engine.get_cell_state(grid, 0, 0) is None


def test_cell_state_conversion():
    grid = create_empty_grid()

    assert grid[9][9] == EMPTY
    assert ai_engine.get_cell_state(grid, 9, 9) == EMPTY
