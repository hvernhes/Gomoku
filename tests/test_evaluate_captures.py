import pytest
from ai_engine import HeuristicWeights, compute_captures


@pytest.fixture
def weights():
    return HeuristicWeights(
        10, 20, 30,
        40, 50, 60,
        70,
        80, 90, 100, 110, 120,
        130, 140,
    )


@pytest.mark.parametrize(
    "possible_captures, expected",
    [
        (0, 0),
        (1, 130),
        (2, 260),
        (3, 390),
        (5, 650),
    ],
)
def test_compute_captures(possible_captures, expected, weights):
    assert compute_captures(possible_captures, weights) == expected
