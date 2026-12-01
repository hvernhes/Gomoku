
from ai_engine import (
    CellState,
    Alignment,
    Coordinate,
    add_alignment,
    same_alignment,
)

BLACK = CellState.BLACK
WHITE = CellState.WHITE
EMPTY = CellState.EMPTY


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_alignment(cells, broken=False, free=2):
    return Alignment(
        [Coordinate(row, column) for row, column in cells],
        broken,
        free,
    )


def create_empty_grid():
    return [[EMPTY for _ in range(19)] for _ in range(19)]


# ---------------------------------------------------------------------------
# Tests: same_alignment
# ---------------------------------------------------------------------------

def test_same_alignment_same_order():
    first = make_alignment([(5, 5), (5, 6), (5, 7)])
    second = make_alignment([(5, 5), (5, 6), (5, 7)])

    assert same_alignment(first, second)


def test_same_alignment_different_order():
    first = make_alignment([(5, 5), (5, 6), (5, 7)])
    second = make_alignment([(5, 7), (5, 5), (5, 6)])

    assert same_alignment(first, second)


def test_different_alignment_different_size():
    first = make_alignment([(5, 5), (5, 6), (5, 7)])
    second = make_alignment([(5, 5), (5, 6)])

    assert not same_alignment(first, second)


def test_different_alignment_same_size():
    first = make_alignment([(5, 5), (5, 6), (5, 7)])
    second = make_alignment([(5, 5), (5, 6), (6, 7)])

    assert not same_alignment(first, second)


def test_same_alignment_ignores_properties():
    first = make_alignment([(5, 5), (5, 6), (5, 7)], False, 2)
    second = make_alignment([(5, 5), (5, 6), (5, 7)], True, 0)

    assert same_alignment(first, second)


# ---------------------------------------------------------------------------
# Tests: add_alignment
# ---------------------------------------------------------------------------

def test_add_alignment_with_three_stones():
    grid = create_empty_grid()

    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    alignments = []

    alignments = add_alignment(
        alignments, grid,
        Coordinate(9, 9), (0, 1),
        BLACK, WHITE, False,
    )

    assert len(alignments) == 1
    assert len(alignments[0].cells) == 3


def test_add_alignment_with_less_than_three_stones():
    grid = create_empty_grid()

    grid[9][9] = BLACK
    grid[9][10] = BLACK

    alignments = []

    alignments = add_alignment(
        alignments, grid,
        Coordinate(9, 9), (0, 1),
        BLACK, WHITE, False,
    )

    assert len(alignments) == 0


def test_add_alignment_does_not_add_duplicates():
    grid = create_empty_grid()

    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    alignments = []

    alignments = add_alignment(
        alignments, grid,
        Coordinate(9, 9), (0, 1),
        BLACK, WHITE, False,
    )

    alignments = add_alignment(
        alignments, grid,
        Coordinate(9, 11), (0, -1),
        BLACK, WHITE, False,
    )

    assert len(alignments) == 1


def test_add_alignment_properties():
    grid = create_empty_grid()

    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    alignments = []

    alignments = add_alignment(
        alignments, grid,
        Coordinate(9, 9), (0, 1),
        BLACK, WHITE, True,
    )

    assert len(alignments) == 1
    assert alignments[0].broken is False
    assert alignments[0].free == 1


def test_add_alignment_keeps_different_alignments():
    grid = create_empty_grid()

    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    grid[10][9] = BLACK
    grid[10][10] = BLACK
    grid[10][11] = BLACK

    alignments = []

    alignments = add_alignment(
        alignments, grid,
        Coordinate(9, 9), (0, 1),
        BLACK, WHITE, False,
    )

    alignments = add_alignment(
        alignments, grid,
        Coordinate(10, 9), (0, 1),
        BLACK, WHITE, False,
    )

    assert len(alignments) == 2
