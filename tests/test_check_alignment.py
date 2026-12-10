from ai_engine import (
    Alignment,
    Coordinate,
    check_alignment,
    get_alignment,
    same_alignment
)
from helpers import (
    create_empty_grid,
    make_player_situation,
    BLACK,
    WHITE
)


def test_adds_horizontal_alignment_to_player_situation():
    grid = create_empty_grid()

    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    situation = make_player_situation()

    check_alignment(
        grid, Coordinate(9, 9), BLACK, situation
    )

    assert len(situation.alignments) == 1
    assert len(situation.alignments[0].cells) >= 3


def test_adds_vertical_alignment_to_player_situation():
    grid = create_empty_grid()

    grid[9][9] = BLACK
    grid[10][9] = BLACK
    grid[11][9] = BLACK

    situation = make_player_situation()

    check_alignment(
        grid, Coordinate(9, 9), BLACK, situation
    )

    assert len(situation.alignments) == 1


def test_adds_diagonal_alignment_to_player_situation():
    grid = create_empty_grid()

    grid[9][9] = BLACK
    grid[10][10] = BLACK
    grid[11][11] = BLACK

    situation = make_player_situation()

    check_alignment(
        grid, Coordinate(9, 9), BLACK, situation
    )

    assert len(situation.alignments) == 1


def test_does_not_add_alignment_when_no_alignment_exists():
    grid = create_empty_grid()

    situation = make_player_situation()

    check_alignment(
        grid, Coordinate(9, 9), BLACK, situation
    )

    assert situation.alignments == []


def test_does_not_add_opponent_alignment():
    grid = create_empty_grid()

    grid[9][9] = WHITE
    grid[9][10] = WHITE
    grid[9][11] = WHITE

    situation = make_player_situation()

    check_alignment(
        grid, Coordinate(9, 9), BLACK, situation
    )

    assert situation.alignments == []


def test_get_alignment():
    grid = create_empty_grid()

    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    situation = make_player_situation()

    alignments = get_alignment(
        grid,
        Coordinate(9, 9),
        BLACK,
        situation,
    )

    assert len(alignments) == 1


def test_same_alignment_returns_false_for_different_alignments():
    first = Alignment(
        [
            Coordinate(5, 5),
            Coordinate(5, 6),
            Coordinate(5, 7),
        ],
        3,
        False,
        2,
        True
    )

    second = Alignment(
        [
            Coordinate(9, 9),
            Coordinate(9, 10),
            Coordinate(9, 11),
        ],
        3,
        False,
        2,
        True
    )

    assert same_alignment(first, second) is False


def test_same_alignment_returns_true_for_identical_alignments():
    first = Alignment(
        [
            Coordinate(5, 5),
            Coordinate(5, 6),
            Coordinate(5, 7),
        ],
        3,
        False,
        2,
        True
    )

    second = Alignment(
        [
            Coordinate(5, 7),
            Coordinate(5, 5),
            Coordinate(5, 6),
        ],
        3,
        False,
        2,
        True
    )

    assert same_alignment(first, second) is True


def test_does_not_duplicate_existing_alignment():
    grid = create_empty_grid()

    grid[9][8] = BLACK
    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    situation = make_player_situation()

    check_alignment(
        grid, Coordinate(9, 8), BLACK, situation
    )

    check_alignment(
        grid, Coordinate(9, 8), BLACK, situation
    )

    assert len(situation.alignments) == 1
