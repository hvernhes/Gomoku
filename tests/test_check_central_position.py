import pytest

from ai_engine import (
    Coordinate,
    PlayerSituation,
    check_central_position,
)

from heuristic import CENTRAL, CENTRAL_MEDIUM, CENTRAL_FAR
from board import NUMBER_OF_CELLS


def create_player_situation(central_position=0):
    situation = PlayerSituation([], 0, 0, [], 0)
    situation.central_position = central_position
    return situation


def expected_central_score(row, column):
    score = 0

    if (
        CENTRAL_FAR <= row <= NUMBER_OF_CELLS - 1 - CENTRAL_FAR
        and CENTRAL_FAR <= column <= NUMBER_OF_CELLS - 1 - CENTRAL_FAR
    ):
        score += 1

    if (
        CENTRAL_MEDIUM <= row <= NUMBER_OF_CELLS - 1 - CENTRAL_MEDIUM
        and CENTRAL_MEDIUM <= column <= NUMBER_OF_CELLS - 1 - CENTRAL_MEDIUM
    ):
        score += 1

    if (
        CENTRAL <= row <= NUMBER_OF_CELLS - 1 - CENTRAL
        and CENTRAL <= column <= NUMBER_OF_CELLS - 1 - CENTRAL
    ):
        score += 1

    return score


@pytest.mark.parametrize(
    "row, column",
    [
        (0, 0),
        (0, 9),
        (9, 0),
        (18, 18),
        (9, 9),
        (CENTRAL_FAR, CENTRAL_FAR),
        (CENTRAL_MEDIUM, CENTRAL_MEDIUM),
        (CENTRAL, CENTRAL),
        (NUMBER_OF_CELLS - 1 - CENTRAL, NUMBER_OF_CELLS - 1 - CENTRAL),
    ],
)
def test_check_central_position(row, column):
    situation = create_player_situation()

    check_central_position(
        Coordinate(row, column),
        situation,
    )

    assert situation.central_position == expected_central_score(row, column)


def test_check_central_position_accumulates_score():
    situation = create_player_situation(central_position=5)

    check_central_position(
        Coordinate(9, 9),
        situation,
    )

    assert situation.central_position == 5 + expected_central_score(9, 9)


def test_check_central_position_does_not_change_other_fields():
    situation = create_player_situation()

    check_central_position(
        Coordinate(9, 9),
        situation,
    )

    assert situation.possible_captures == 0
    assert situation.captured_stones == 0
    assert situation.alignments == []
