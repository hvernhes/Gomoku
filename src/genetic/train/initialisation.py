import copy
import random
from src.ai.weights import HeuristicWeights
from src.genetic.train.mutation import mutate


def generate_opponents(
        reference: HeuristicWeights,
        opponent_archive: list[HeuristicWeights]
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

    if opponent_archive:
        historical = random.sample(
            opponent_archive,
            min(3, len(opponent_archive))
        )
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
