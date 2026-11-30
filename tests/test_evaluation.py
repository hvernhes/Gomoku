import pytest
import ai_engine


def create_weights() -> ai_engine.HeuristicWeights:
    weights = ai_engine.HeuristicWeights(*([0] * 14))

    weights.three_blocked_stones = 10
    weights.three_half_blocked_stones = 20
    weights.three_open_stones = 30

    weights.four_blocked_stones = 40
    weights.four_half_blocked_stones = 50
    weights.four_open_stones = 60

    weights.five_open_stones = 70

    return weights


def create_alignment(
    number_of_stones: int,
    broken: bool = False,
    free: int = 0
) -> ai_engine.Alignment:

    cells = [
        ai_engine.Coordinate(9, column)
        for column in range(number_of_stones)
    ]

    return ai_engine.Alignment(cells, broken, free)


def test_empty_alignments() -> None:
    weights = create_weights()

    score = ai_engine.evaluate_alignments([], weights)

    assert score == 0


@pytest.mark.parametrize(
    "number_of_stones, broken, free, expected",
    [
        (2, False, 2, 0),

        (3, False, 0, 10),
        (3, False, 1, 20),
        (3, False, 2, 30),

        (4, False, 0, 40),
        (4, False, 1, 50),
        (4, False, 2, 60),

        (4, True, 2, 50),

        (5, False, 0, 70),
        (5, False, 1, 70),
        (5, False, 2, 70),

        (5, True, 2, 50),
    ]
)
def test_evaluate_alignment(
    number_of_stones: int,
    broken: bool,
    free: int,
    expected: int
) -> None:

    weights = create_weights()
    alignment = create_alignment(number_of_stones, broken, free)

    score = ai_engine.evaluate_alignments([alignment], weights)

    assert score == expected


def test_multiple_alignments() -> None:
    weights = create_weights()

    alignments = [
        create_alignment(3, free=2),
        create_alignment(4, free=1),
        create_alignment(5, free=0)
    ]

    score = ai_engine.evaluate_alignments(alignments, weights)

    assert score == 30 + 50 + 70
