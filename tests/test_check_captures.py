from ai_engine import (
    CellState,
    Coordinate,
    PlayerSituation,
    check_captures,
)


BLACK = CellState.BLACK
WHITE = CellState.WHITE
EMPTY = CellState.EMPTY


def create_empty_grid():
    return [[EMPTY for _ in range(19)] for _ in range(19)]


def create_player_situation(
    possible_captures=0,
    captured_stones=0,
    central_position=0,
    alignments=None,
):
    situation = PlayerSituation([], 0, 0, 0)

    situation.possible_captures = possible_captures
    situation.captured_stones = captured_stones
    situation.central_position = central_position
    situation.alignments = [] if alignments is None else alignments

    return situation


def test_check_captures_updates_possible_captures():
    grid = create_empty_grid()
    row, column = 9, 9

    grid[row][column] = BLACK
    grid[row][column + 1] = WHITE
    grid[row][column + 2] = WHITE

    situation = create_player_situation()

    result = check_captures(
        grid,
        Coordinate(row, column),
        CellState.BLACK,
        situation,
    )

    assert result.possible_captures == 1


def test_check_captures_accumulates_possible_captures():
    grid = create_empty_grid()
    row, column = 9, 9

    grid[row][column] = BLACK
    grid[row][column + 1] = WHITE
    grid[row][column + 2] = WHITE

    situation = create_player_situation(possible_captures=3)

    result = check_captures(
        grid,
        Coordinate(row, column),
        CellState.BLACK,
        situation,
    )

    assert result.possible_captures == 4


def test_check_captures_counts_multiple_directions():
    grid = create_empty_grid()
    row, column = 9, 9

    grid[row][column] = BLACK

    # Capture horizontale
    grid[row][column + 1] = WHITE
    grid[row][column + 2] = WHITE

    # Capture verticale
    grid[row + 1][column] = WHITE
    grid[row + 2][column] = WHITE

    situation = create_player_situation()

    result = check_captures(
        grid,
        Coordinate(row, column),
        CellState.BLACK,
        situation,
    )

    assert result.possible_captures == 2


def test_check_captures_does_not_change_other_fields():
    grid = create_empty_grid()
    row, column = 9, 9

    grid[row][column] = BLACK
    grid[row][column + 1] = WHITE
    grid[row][column + 2] = WHITE

    situation = create_player_situation(
        possible_captures=2,
        captured_stones=4,
        central_position=5,
    )

    result = check_captures(
        grid,
        Coordinate(row, column),
        CellState.BLACK,
        situation,
    )

    assert result.possible_captures == 3
    assert result.captured_stones == 4
    assert result.central_position == 5
    assert result.alignments == []


def test_check_captures_returns_unchanged_situation_when_no_capture():
    grid = create_empty_grid()
    row, column = 9, 9

    grid[row][column] = BLACK

    situation = create_player_situation(
        possible_captures=2,
        captured_stones=4,
        central_position=5,
    )

    result = check_captures(
        grid,
        Coordinate(row, column),
        CellState.BLACK,
        situation,
    )

    assert result.possible_captures == 2
    assert result.captured_stones == 4
    assert result.central_position == 5
    assert result.alignments == []
