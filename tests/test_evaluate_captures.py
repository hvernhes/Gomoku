import pytest
from ai_engine import HeuristicWeights, compute_captures, Coordinate


@pytest.fixture
def weights():
    return HeuristicWeights(
        20, 30,
        40, 50, 60,
        70,
        80, 90, 100, 110,
        130, 140,
    )


@pytest.mark.parametrize(
    "number_of_captures, expected",
    [
        (0, 0),
        (1, 130),
        (2, 260),
        (3, 390),
        (5, 650),
    ],
)
def test_compute_captures(number_of_captures, expected, weights):
    threaten_cells = [
        (
            Coordinate(0, i),
            Coordinate(1, i),
        )
        for i in range(number_of_captures)
    ]

    opponent_alignments = []

    assert compute_captures(
        weights,
        threaten_cells,
        opponent_alignments,
    ) == expected
