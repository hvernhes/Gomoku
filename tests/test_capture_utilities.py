import pytest
from ai_engine import (
    Coordinate,
    get_capture_possibilities
)
from helpers import (
    BLACK,
    WHITE,
    create_empty_grid,
    make_player_situation
)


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
def test_detects_capture_in_all_directions(direction, sign):
    grid = create_empty_grid()
    player_situation = make_player_situation()

    row, column = 9, 9

    # Motif OXX :
    # O = cellule du joueur (déjà connue)
    # XX = deux pierres adverses
    # La case suivante doit être vide.
    grid[row][column] = BLACK

    for i in range(1, 3):
        grid[
            row + i * sign * direction[0]
        ][
            column + i * sign * direction[1]
        ] = WHITE

    first_adjacent_cell = Coordinate(
        row + sign * direction[0],
        column + sign * direction[1],
    )

    get_capture_possibilities(
        grid,
        first_adjacent_cell,
        (sign * direction[0], sign * direction[1]),
        WHITE,
        player_situation,
    )

    assert player_situation.possible_captures == 1


def test_returns_zero_on_empty_grid():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    get_capture_possibilities(
        grid,
        Coordinate(9, 10),
        (0, 1),
        WHITE,
        player_situation,
    )

    assert player_situation.possible_captures == 0


@pytest.mark.parametrize("wrong_index", [1, 2])
def test_requires_two_opponent_stones(wrong_index):
    grid = create_empty_grid()
    player_situation = make_player_situation()

    # Motif OXX
    grid[9][9] = BLACK
    grid[9][10] = WHITE
    grid[9][11] = WHITE

    # On remplace une des deux cellules vérifiées par BLACK.
    grid[9][10 + wrong_index] = BLACK

    get_capture_possibilities(
        grid,
        Coordinate(9, 10),
        (0, 1),
        WHITE,
        player_situation,
    )

    assert player_situation.possible_captures == 0


@pytest.mark.parametrize("blocking_player", [BLACK, WHITE])
def test_requires_empty_third_cell(blocking_player):
    grid = create_empty_grid()
    player_situation = make_player_situation()

    # OXX, mais la dernière case n'est pas vide.
    grid[9][9] = BLACK
    grid[9][10] = WHITE
    grid[9][11] = WHITE
    grid[9][12] = blocking_player

    get_capture_possibilities(
        grid,
        Coordinate(9, 10),
        (0, 1),
        WHITE,
        player_situation,
    )

    assert player_situation.possible_captures == 0


def test_counts_multiple_directions():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    # Motif OXX horizontal.
    grid[9][9] = BLACK
    grid[9][10] = WHITE
    grid[9][11] = WHITE

    # Motif OXX vertical.
    grid[9][9] = BLACK
    grid[10][9] = WHITE
    grid[11][9] = WHITE

    get_capture_possibilities(
        grid,
        Coordinate(9, 10),
        (0, 1),
        WHITE,
        player_situation,
    )

    get_capture_possibilities(
        grid,
        Coordinate(10, 9),
        (1, 0),
        WHITE,
        player_situation,
    )

    assert player_situation.possible_captures == 2


def test_ignores_out_of_bounds_directions():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    # La première pierre adverse est au bord du plateau.
    # La case suivante est hors limites.
    grid[0][0] = BLACK
    grid[0][1] = WHITE

    get_capture_possibilities(
        grid,
        Coordinate(0, 1),
        (0, -1),
        WHITE,
        player_situation,
    )

    assert player_situation.possible_captures == 0


def test_increments_existing_possible_captures():
    grid = create_empty_grid()
    player_situation = make_player_situation()

    player_situation.possible_captures = 2

    grid[9][10] = WHITE
    grid[9][11] = WHITE

    get_capture_possibilities(
        grid,
        Coordinate(9, 10),
        (0, 1),
        WHITE,
        player_situation,
    )

    assert player_situation.possible_captures == 3
