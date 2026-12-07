import copy
import random
from src.genetic.mutation import mutate
from src.ai.weights import HeuristicWeights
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
    STONE_CAPTURE
)


def generate_opponents(
        reference: HeuristicWeights,
        previous_population: list[HeuristicWeights]
) -> list[HeuristicWeights]:

    opponents = [copy.deepcopy(reference)]

    for strength in (0.1, 0.3, 0.5):
        opponent = copy.deepcopy(reference)

        mutate(
            [opponent],
            mutation_rate=1.0,
            mutation_strength=strength
        )
        opponents.append(opponent)

    if previous_population:
        count = min(3, len(previous_population))
        historical = random.sample(previous_population, count)
        opponents.extend(copy.deepcopy(historical))


    return opponents


def _generate_individual(
) -> HeuristicWeights:

    return HeuristicWeights(
        three_blocked_stones=random.randint(0, 10),
        three_half_blocked_stones=random.randint(0, 10),
        three_open_stones=random.randint(0, 10),
        four_blocked_stones=random.randint(0, 10),
        four_half_blocked_stones=random.randint(0, 10),
        four_open_stones=random.randint(10, 20),
        five_open_stones=random.randint(20, 500),
        capture_one=random.randint(0, 5),
        capture_two=random.randint(5, 10),
        capture_three=random.randint(10, 20),
        capture_four=random.randint(20, 40),
        stone_capture=random.randint(0, 10),
        central_position=random.randint(0, 10),
    )


def generate_population(
        population_size: int
) -> list[HeuristicWeights]:

    return [
        _generate_individual() for _ in range(population_size)
    ]
