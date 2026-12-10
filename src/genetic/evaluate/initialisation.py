from src.ai.weights import HeuristicWeights


def generate_current_ai(
) -> HeuristicWeights:

    return HeuristicWeights(
        three_blocked_stones=0,
        three_half_blocked_stones=1,
        three_open_stones=2,
        four_blocked_stones=1,
        four_half_blocked_stones=1,
        four_open_stones=17,
        five_open_stones=350,
        capture_one=1,
        capture_two=1,
        capture_three=5,
        capture_four=30,
        stone_capture=5,
        central_position=2,
    )


def generate_original_ai(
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
        central_position=1,
    )
