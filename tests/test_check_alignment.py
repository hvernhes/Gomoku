from ai_engine import (
    Alignment,
    CellState,
    Coordinate,
    PlayerSituation,
    check_alignment,
)

BLACK = CellState.BLACK
WHITE = CellState.WHITE
EMPTY = CellState.EMPTY


def create_empty_grid():
    return [[EMPTY for _ in range(19)] for _ in range(19)]


def create_player_situation(alignments=None):
    return PlayerSituation(
        [] if alignments is None else alignments,
        0,
        0,
        0,
    )


def test_adds_horizontal_alignment_to_player_situation():
    grid = create_empty_grid()

    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    situation = create_player_situation()

    result = check_alignment(
        grid, Coordinate(9, 9), BLACK, situation
    )

    assert len(result.alignments) == 1
    assert len(result.alignments[0].cells) >= 3


def test_adds_vertical_alignment_to_player_situation():
    grid = create_empty_grid()

    grid[9][9] = BLACK
    grid[10][9] = BLACK
    grid[11][9] = BLACK

    situation = create_player_situation()

    result = check_alignment(
        grid, Coordinate(9, 9), BLACK, situation
    )

    assert len(result.alignments) == 1


def test_adds_diagonal_alignment_to_player_situation():
    grid = create_empty_grid()

    grid[9][9] = BLACK
    grid[10][10] = BLACK
    grid[11][11] = BLACK

    situation = create_player_situation()

    result = check_alignment(
        grid, Coordinate(9, 9), BLACK, situation
    )

    assert len(result.alignments) == 1


def test_does_not_add_alignment_when_no_alignment_exists():
    grid = create_empty_grid()

    situation = create_player_situation()

    result = check_alignment(
        grid, Coordinate(9, 9), BLACK, situation
    )

    assert result.alignments == []


def test_does_not_add_opponent_alignment():
    grid = create_empty_grid()

    grid[9][9] = WHITE
    grid[9][10] = WHITE
    grid[9][11] = WHITE

    situation = create_player_situation()

    result = check_alignment(
        grid, Coordinate(9, 9), BLACK, situation
    )

    assert result.alignments == []


def test_preserves_existing_alignments():
    grid = create_empty_grid()

    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    existing_alignment = Alignment(
        [
            Coordinate(5, 5),
            Coordinate(5, 6),
            Coordinate(5, 7),
        ],
        False,
        2,
    )

    situation = create_player_situation([existing_alignment])

    result = check_alignment(
        grid, Coordinate(9, 9), BLACK, situation
    )

    assert len(result.alignments) == 2


def test_does_not_duplicate_existing_alignment():
    grid = create_empty_grid()

    grid[9][8] = BLACK
    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    situation = create_player_situation()

    result = check_alignment(
        grid, Coordinate(9, 8), BLACK, situation
    )

    result = check_alignment(
        grid, Coordinate(9, 8), BLACK, result
    )

    assert len(result.alignments) == 1
