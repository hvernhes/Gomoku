import pytest
from ai_engine import (
    add_alignment,
    Alignment,
    Coordinate,
    get_alignment,
    get_alignment_properties,
    handle_blocked_adjacent_cell,
    handle_empty_adjacent_cell,
    handle_same_player_adjacent_cell,
    same_alignment,
    start_of_alignment
)
from helpers import (
    make_alignment,
    create_empty_grid,
    make_player_situation,
    get_coordinates,
    BLACK,
    EMPTY,
    WHITE
)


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
    player_situation = make_player_situation()

    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    alignments = []
    alignments = add_alignment(
        alignments,
        grid,
        Coordinate(9, 9), (0, 1),
        BLACK, WHITE, False, 0,
        player_situation,
    )

    assert len(alignments) == 1
    assert alignments[0].stones_count == 3


def test_add_alignment_with_less_than_three_stones():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    grid[9][9] = BLACK
    grid[9][10] = BLACK

    alignments = []

    alignments = add_alignment(
        alignments, grid,
        Coordinate(9, 9), (0, 1),
        BLACK, WHITE, False, 0,
        player_situation,
    )

    assert len(alignments) == 0


def test_add_alignment_does_not_add_duplicates():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    alignments = []

    alignments = add_alignment(
        alignments, grid,
        Coordinate(9, 9), (0, 1),
        BLACK, WHITE, False, 0,
        player_situation,
    )

    alignments = add_alignment(
        alignments, grid,
        Coordinate(9, 11), (0, -1),
        BLACK, WHITE, False, 0,
        player_situation,
    )

    assert len(alignments) == 1


def test_add_alignment_properties():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    alignments = []

    alignments = add_alignment(
        alignments, grid,
        Coordinate(9, 9), (0, 1),
        BLACK, WHITE, True, 0,
        player_situation,
    )

    assert len(alignments) == 1
    assert alignments[0].broken is False
    assert alignments[0].free == 1


def test_add_alignment_keeps_different_alignments():
    grid = create_empty_grid()
    player_situation = make_player_situation()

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
        BLACK, WHITE, False, 0,
        player_situation,
    )

    alignments = add_alignment(
        alignments, grid,
        Coordinate(10, 9), (0, 1),
        BLACK, WHITE, False, 0,
        player_situation,
    )

    assert len(alignments) == 2


# ---------------------------------------------------------------------------
# Tests: capture detection during add_alignment
# ---------------------------------------------------------------------------

def test_add_alignment_detects_possible_capture():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    # BLACK WHITE WHITE EMPTY
    grid[9][9] = BLACK
    grid[9][10] = WHITE
    grid[9][11] = WHITE

    alignments = []

    alignments = add_alignment(
        alignments, grid,
        Coordinate(9, 9), (0, 1),
        BLACK, WHITE, False, 0,
        player_situation,
    )

    assert player_situation.possible_captures == 1


# ---------------------------------------------------------------------------
# Tests: get_alignment_properties
# ---------------------------------------------------------------------------

def test_contiguous_alignment():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    cells, stones_count, has_hole, second_blocked_end, empty_space = get_alignment_properties(
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
        player_situation,
    )

    assert get_coordinates(cells[:stones_count]) == [
        (9, 9),
        (9, 10),
        (9, 11),
    ]
    assert stones_count == 3
    assert has_hole is False
    assert second_blocked_end is False
    assert player_situation.possible_captures == 0


def test_alignment_blocked_by_opponent():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = WHITE

    cells, stones_count, has_hole, second_blocked_end, empty_space = get_alignment_properties(
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
        player_situation,
    )

    assert get_coordinates(cells[:stones_count]) == [
        (9, 9),
        (9, 10),
    ]
    assert has_hole is False
    assert second_blocked_end is True
    assert player_situation.possible_captures == 0


def test_alignment_with_one_gap():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][12] = BLACK

    cells, stones_count, has_hole, second_blocked_end, empty_space = get_alignment_properties(
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
        player_situation,
    )

    assert get_coordinates(cells[:stones_count]) == [
        (9, 9),
        (9, 10),
        (9, 12),
    ]
    assert has_hole is True
    assert second_blocked_end is False
    assert player_situation.possible_captures == 0


def test_alignment_reaches_board_edge():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    grid[9][16] = BLACK
    grid[9][17] = BLACK
    grid[9][18] = BLACK

    cells, stones_count, has_hole, second_blocked_end, empty_space = get_alignment_properties(
        grid,
        Coordinate(9, 16),
        (0, 1),
        BLACK,
        WHITE,
        player_situation,
    )

    assert get_coordinates(cells[:stones_count]) == [
        (9, 16),
        (9, 17),
        (9, 18),
    ]
    assert has_hole is False
    assert second_blocked_end is True
    assert player_situation.possible_captures == 0


# ---------------------------------------------------------------------------
# Tests: capture detection
# ---------------------------------------------------------------------------

def test_alignment_detects_possible_capture():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    # BLACK WHITE WHITE EMPTY
    grid[9][9] = BLACK
    grid[9][10] = WHITE
    grid[9][11] = WHITE

    cells, stones_count, has_hole, second_blocked_end, empty_space = get_alignment_properties(
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
        player_situation,
    )

    assert player_situation.possible_captures == 1


def test_alignment_does_not_detect_capture_without_empty_cell():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    # BLACK WHITE WHITE BLACK
    grid[9][9] = BLACK
    grid[9][10] = WHITE
    grid[9][11] = WHITE
    grid[9][12] = BLACK

    cells, stones_count, has_hole, second_blocked_end, empty_space = get_alignment_properties(
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
        player_situation,
    )

    assert player_situation.possible_captures == 0


# ---------------------------------------------------------------------------
# Tests: handle_blocked_adjacent_cell
# ---------------------------------------------------------------------------

def test_first_end_is_marked_as_blocked():
    grid = create_empty_grid()
    player_situation = make_player_situation()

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
        None,
        player_situation,
    )

    assert len(result) == 1
    assert result[0].free == 1


def test_does_not_add_alignment_with_less_than_three_stones():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    grid[9][8] = BLACK
    grid[9][9] = BLACK

    result = handle_blocked_adjacent_cell(
        [],
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
        None,
        player_situation,
    )

    assert len(result) == 0


def test_does_not_add_duplicate_alignment():
    grid = create_empty_grid()
    player_situation = make_player_situation()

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
        None,
        player_situation,
    )

    alignments = handle_blocked_adjacent_cell(
        alignments,
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
        None,
        player_situation,
    )

    assert len(alignments) == 1


# ---------------------------------------------------------------------------
# Tests: capture detection
# ---------------------------------------------------------------------------

def test_detects_possible_capture():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    # BLACK WHITE WHITE EMPTY
    grid[9][9] = BLACK
    grid[9][10] = WHITE
    grid[9][11] = WHITE

    result = handle_blocked_adjacent_cell(
        [],
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
        Coordinate(9, 10),
        player_situation,
    )

    assert player_situation.possible_captures == 1


# ---------------------------------------------------------------------------
# Tests: handle_same_player_adjacent_cell
# ---------------------------------------------------------------------------

def test_adds_alignment_when_opposite_cell_is_opponent():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    grid[9][8] = WHITE

    result = handle_same_player_adjacent_cell(
        [],
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
        player_situation,
    )

    assert len(result) == 1
    assert result[0].broken is False
    assert result[0].free == 1


def test_adds_alignment_when_opposite_cell_is_out_of_bounds():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    grid[9][0] = BLACK
    grid[9][1] = BLACK
    grid[9][2] = BLACK

    result = handle_same_player_adjacent_cell(
        [],
        grid,
        Coordinate(9, 0),
        (0, 1),
        BLACK,
        WHITE,
        player_situation,
    )

    assert len(result) == 1
    assert result[0].free == 1


def test_adds_alignment_when_second_opposite_cell_is_empty():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    result = handle_same_player_adjacent_cell(
        [],
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
        player_situation,
    )

    assert len(result) == 1
    assert result[0].broken is False
    assert result[0].free == 2


def test_adds_alignment_when_second_opposite_cell_is_opponent():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    grid[9][7] = WHITE

    result = handle_same_player_adjacent_cell(
        [],
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
        player_situation,
    )

    assert len(result) == 1
    assert result[0].free == 2


def test_does_not_add_alignment_when_second_opposite_cell_is_player():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    grid[9][7] = BLACK

    result = handle_same_player_adjacent_cell(
        [],
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
        player_situation,
    )

    assert result == []


def test_preserves_existing_alignments_when_no_alignment_is_added():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK
    grid[9][7] = BLACK

    existing_alignment = Alignment(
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

    result = handle_same_player_adjacent_cell(
        [existing_alignment],
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
        player_situation,
    )

    assert len(result) == 1
    assert result[0].stones_count == 3


# ---------------------------------------------------------------------------
# Tests: handle_empty_adjacent_cell
# ---------------------------------------------------------------------------

def test_adds_alignment_in_positive_direction():
    grid = create_empty_grid()

    # Trois pierres noires à droite de la cellule de départ.
    grid[9][10] = BLACK
    grid[9][11] = BLACK
    grid[9][12] = BLACK

    player_situation = make_player_situation()

    result = handle_empty_adjacent_cell(
        [],
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
        player_situation,
    )

    assert len(result) == 1
    assert result[0].stones_count == 4


def test_adds_alignment_in_negative_direction():
    grid = create_empty_grid()

    # Trois pierres noires à gauche de la cellule de départ.
    grid[9][6] = BLACK
    grid[9][7] = BLACK
    grid[9][8] = BLACK

    player_situation = make_player_situation()

    result = handle_empty_adjacent_cell(
        [],
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
        player_situation,
    )

    assert len(result) == 1
    assert result[0].stones_count == 4


def test_does_not_add_alignment_when_sign_is_zero():
    grid = create_empty_grid()

    # Deux pierres noires de chaque côté de la cellule de départ.
    grid[9][7] = BLACK
    grid[9][8] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    player_situation = make_player_situation()

    result = handle_empty_adjacent_cell(
        [],
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
        player_situation,
    )

    assert result == []


def test_does_not_add_alignment_with_less_than_three_stones():
    grid = create_empty_grid()

    # Seulement une pierre noire à droite.
    grid[9][10] = BLACK

    player_situation = make_player_situation()

    result = handle_empty_adjacent_cell(
        [],
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
        player_situation,
    )

    assert result == []


def test_preserves_existing_alignments_when_sign_is_zero():
    grid = create_empty_grid()

    existing_alignment = make_alignment(
        [(5, 5), (5, 6), (5, 7)]
    )

    alignments = [existing_alignment]

    # Deux pierres de chaque côté : sign == 0.
    grid[9][7] = BLACK
    grid[9][8] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    player_situation = make_player_situation()

    result = handle_empty_adjacent_cell(
        alignments,
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
        player_situation,
    )

    assert len(result) == 1
    assert result[0].stones_count == 3


# ---------------------------------------------------------------------------
# Tests: get_alignment
# ---------------------------------------------------------------------------

def test_detects_possible_capture():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    # BLACK WHITE WHITE EMPTY
    grid[9][9] = BLACK
    grid[9][10] = WHITE
    grid[9][11] = WHITE

    get_alignment(
        grid,
        Coordinate(9, 9),
        BLACK,
        player_situation,
    )

    assert player_situation.possible_captures == 1


def test_returns_empty_list_when_no_alignment_exists():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    result = get_alignment(
        grid,
        Coordinate(9, 9),
        BLACK,
        player_situation,
    )

    assert result == []


def test_finds_horizontal_alignment():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    result = get_alignment(
        grid,
        Coordinate(9, 9),
        BLACK,
        player_situation,
    )

    assert len(result) == 1
    assert len(result[0].cells) >= 3


def test_finds_vertical_alignment():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    grid[9][9] = BLACK
    grid[10][9] = BLACK
    grid[11][9] = BLACK

    result = get_alignment(
        grid,
        Coordinate(9, 9),
        BLACK,
        player_situation,
    )

    assert len(result) == 1
    assert len(result[0].cells) >= 3


def test_finds_diagonal_alignment():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    grid[9][9] = BLACK
    grid[10][10] = BLACK
    grid[11][11] = BLACK

    result = get_alignment(
        grid,
        Coordinate(9, 9),
        BLACK,
        player_situation,
    )

    assert len(result) == 1
    assert len(result[0].cells) >= 3


def test_finds_other_diagonal_alignment():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    grid[9][9] = BLACK
    grid[10][8] = BLACK
    grid[11][7] = BLACK

    result = get_alignment(
        grid,
        Coordinate(9, 9),
        BLACK,
        player_situation,
    )

    assert len(result) == 1
    assert len(result[0].cells) >= 3


def test_does_not_find_opponent_alignment():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    grid[9][9] = WHITE
    grid[9][10] = WHITE
    grid[9][11] = WHITE

    result = get_alignment(
        grid,
        Coordinate(9, 9),
        BLACK,
        player_situation,
    )

    assert result == []


def test_does_not_duplicate_same_alignment():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    grid[9][8] = BLACK
    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    result = get_alignment(
        grid,
        Coordinate(9, 8),
        BLACK,
        player_situation,
    )

    assert len(result) == 1


def test_finds_multiple_alignments_on_different_axes():
    grid = create_empty_grid()
    player_situation = make_player_situation()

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
        player_situation,
    )

    assert len(result) == 2


def test_ignores_alignments_below_three_stones():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    grid[9][9] = BLACK
    grid[9][10] = BLACK

    result = get_alignment(
        grid,
        Coordinate(9, 9),
        BLACK,
        player_situation,
    )

    assert result == []


# ---------------------------------------------------------------------------
# Tests: get_alignment
# ---------------------------------------------------------------------------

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


def test_get_alignment_counts_multiple_capture_directions():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    row, column = 9, 9

    grid[row][column] = BLACK

    # Capture horizontale
    grid[row][column + 1] = WHITE
    grid[row][column + 2] = WHITE

    # Capture verticale
    grid[row + 1][column] = WHITE
    grid[row + 2][column] = WHITE

    get_alignment(
        grid,
        Coordinate(row, column),
        BLACK,
        player_situation,
    )

    assert player_situation.possible_captures == 2


def test_get_alignment_does_not_change_other_fields():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    row, column = 9, 9

    grid[row][column] = BLACK
    grid[row][column + 1] = WHITE
    grid[row][column + 2] = WHITE

    player_situation.captured_stones = 4
    player_situation.central_position = 5

    get_alignment(
        grid,
        Coordinate(row, column),
        BLACK,
        player_situation,
    )

    assert player_situation.possible_captures == 1
    assert player_situation.captured_stones == 4
    assert player_situation.central_position == 5
    assert player_situation.alignments == []


def test_five_potential_when_both_ends_are_empty():
    grid = create_empty_grid()

    # .XXX.
    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    result = get_alignment(
        grid,
        Coordinate(9, 9),
        BLACK,
        make_player_situation(),
    )

    assert len(result) == 1
    assert result[0].has_five_potential is True


def test_five_potential_when_one_end_is_blocked():
    grid = create_empty_grid()

    # ..XXXO
    grid[9][10] = BLACK
    grid[9][11] = BLACK
    grid[9][12] = BLACK
    grid[9][13] = WHITE

    result = get_alignment(
        grid,
        Coordinate(9, 10),
        BLACK,
        make_player_situation(),
    )

    assert len(result) == 1
    assert result[0].has_five_potential is True


def test_no_five_potential_when_both_ends_are_blocked():
    grid = create_empty_grid()

    # O.XXXO
    grid[9][8] = WHITE
    grid[9][10] = BLACK
    grid[9][11] = BLACK
    grid[9][12] = BLACK
    grid[9][13] = WHITE

    result = get_alignment(
        grid,
        Coordinate(9, 10),
        BLACK,
        make_player_situation(),
    )

    assert len(result) == 1
    assert result[0].has_five_potential is False


def test_five_potential_with_a_gap_between_stones():
    grid = create_empty_grid()

    # O.XX.XO
    grid[9][8] = WHITE
    grid[9][10] = BLACK
    grid[9][11] = BLACK
    grid[9][13] = BLACK
    grid[9][14] = WHITE

    result = get_alignment(
        grid,
        Coordinate(9, 10),
        BLACK,
        make_player_situation(),
    )

    assert len(result) == 1
    assert result[0].has_five_potential is True


def test_no_five_potential_when_three_stones_are_surrounded():
    grid = create_empty_grid()

    # OXXXO
    grid[9][9] = WHITE
    grid[9][10] = BLACK
    grid[9][11] = BLACK
    grid[9][12] = BLACK
    grid[9][13] = WHITE

    result = get_alignment(
        grid,
        Coordinate(9, 10),
        BLACK,
        make_player_situation(),
    )

    assert len(result) == 1
    assert result[0].has_five_potential is False
