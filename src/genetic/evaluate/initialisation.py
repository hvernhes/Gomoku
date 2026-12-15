import random
from src.genetic.weights import HeuristicWeights


def generate_current_ai(
) -> HeuristicWeights:

    return HeuristicWeights(
        three_half_blocked_stones=4,
        three_open_stones=8,
        four_blocked_stones=2,
        four_half_blocked_stones=6,
        four_open_stones=45,
        five_open_stones=320,
        capture_one=2,
        capture_two=14,
        capture_three=30,
        capture_four=50,
        stone_capture=5,
        central_position=1,
    )


def generate_original_ai(
) -> HeuristicWeights:

    return HeuristicWeights(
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


def generate_opponent(
) -> HeuristicWeights:

    return HeuristicWeights(
        three_half_blocked_stones=random.randint(1, 10),
        three_open_stones=random.randint(8, 50),
        four_blocked_stones=random.randint(2, 40),
        four_half_blocked_stones=random.randint(5, 200),
        four_open_stones=random.randint(26, 2000),
        five_open_stones=random.randint(112, 100000),
        capture_one=random.randint(1, 10),
        capture_two=random.randint(8, 100),
        capture_three=random.randint(12, 500),
        capture_four=random.randint(90, 1000),
        stone_capture=random.randint(5, 300),
        central_position=random.randint(1, 2),
    )
