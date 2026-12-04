from dataclasses import dataclass
from heuristic import (
    THREE_BLOCKED_STONES,
    THREE_HALF_BLOCKED_STONES,
    THREE_OPEN_STONES,
    FOUR_BLOCKED_STONES,
    FOUR_HALF_BLOCKED_STONES,
    FOUR_OPEN_STONES,
    FIVE_OPEN_STONES,
    CAPTURE_ONE,
    CAPTURE_TWO,
    CAPTURE_THREE,
    CAPTURE_FOUR,
    STONE_CAPTURE,
    CENTRAL_POSITION
)
import ai_engine


@dataclass
class HeuristicWeights:
        three_blocked_stones: int
        three_half_blocked_stones: int
        three_open_stones: int
        four_blocked_stones: int
        four_half_blocked_stones: int
        four_open_stones: int
        five_open_stones: int
        capture_one: int
        capture_two: int
        capture_three: int
        capture_four: int
        stone_capture: int
        central_position: int


def generate_reference(
) -> HeuristicWeights:

    return HeuristicWeights(
        three_blocked_stones=THREE_BLOCKED_STONES,
        three_half_blocked_stones=THREE_HALF_BLOCKED_STONES,
        three_open_stones=THREE_OPEN_STONES,
        four_blocked_stones=FOUR_BLOCKED_STONES,
        four_half_blocked_stones=FOUR_HALF_BLOCKED_STONES,
        four_open_stones=FOUR_OPEN_STONES,
        five_open_stones=FIVE_OPEN_STONES,
        capture_one=CAPTURE_ONE,
        capture_two=CAPTURE_TWO,
        capture_three=CAPTURE_THREE,
        capture_four=CAPTURE_FOUR,
        stone_capture=STONE_CAPTURE,
        central_position=CENTRAL_POSITION
    )


def generate_original(
) -> HeuristicWeights:

    return HeuristicWeights(
        three_blocked_stones=5,
        three_half_blocked_stones=10,
        three_open_stones=50,
        four_blocked_stones=40,
        four_half_blocked_stones=200,
        four_open_stones=2000,
        five_open_stones=100000,
        capture_one=10,
        capture_two=100,
        capture_three=500,
        capture_four=1000,
        stone_capture=300,
        central_position=1
    )


def convert_weights(
    weights: HeuristicWeights
) -> ai_engine.HeuristicWeights:

    return ai_engine.HeuristicWeights(
        weights.three_blocked_stones,
        weights.three_half_blocked_stones,
        weights.three_open_stones,
        weights.four_blocked_stones,
        weights.four_half_blocked_stones,
        weights.four_open_stones,
        weights.five_open_stones,
        weights.capture_one,
        weights.capture_two,
        weights.capture_three,
        weights.capture_four,
        weights.stone_capture,
        weights.central_position
    )