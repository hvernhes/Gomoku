from ai_engine import (
    Alignment,
    CellState,
    Coordinate,
    handle_same_player_adjacent_cell,
)

EMPTY = CellState.EMPTY
BLACK = CellState.BLACK
WHITE = CellState.WHITE


def create_empty_grid():
    return [[EMPTY for _ in range(19)] for _ in range(19)]


def test_adds_alignment_when_opposite_cell_is_opponent():
    grid = create_empty_grid()

    # Trois pierres noires dans la direction de l'alignement.
    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    # L'adversaire bloque l'autre extrémité.
    grid[9][8] = WHITE

    result = handle_same_player_adjacent_cell(
        [],
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
    )

    assert len(result) == 1
    assert result[0].broken is False
    assert result[0].free == 1


def test_adds_alignment_when_opposite_cell_is_out_of_bounds():
    grid = create_empty_grid()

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
    )

    assert len(result) == 1
    assert result[0].free == 1


def test_adds_alignment_when_second_opposite_cell_is_empty():
    grid = create_empty_grid()

    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    # La première et la deuxième cellules opposées sont vides.
    result = handle_same_player_adjacent_cell(
        [],
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
    )

    assert len(result) == 1
    assert result[0].broken is False
    assert result[0].free == 2


def test_adds_alignment_when_second_opposite_cell_is_opponent():
    grid = create_empty_grid()

    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    # Première cellule opposée vide, deuxième occupée par l'adversaire.
    grid[9][7] = WHITE

    result = handle_same_player_adjacent_cell(
        [],
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
    )

    assert len(result) == 1
    assert result[0].free == 2


def test_does_not_add_alignment_when_second_opposite_cell_is_player():
    grid = create_empty_grid()

    grid[9][9] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    # La première cellule opposée est vide.
    # La deuxième contient une pierre du joueur.
    grid[9][7] = BLACK

    result = handle_same_player_adjacent_cell(
        [],
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
    )

    assert result == []


def test_preserves_existing_alignments_when_no_alignment_is_added():
    grid = create_empty_grid()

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
        False,
        2,
    )

    result = handle_same_player_adjacent_cell(
        [existing_alignment],
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
    )

    assert len(result) == 1
    assert len(result[0].cells) == 3
