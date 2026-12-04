import random
from dataclasses import fields
from src.ai.weights import HeuristicWeights


def mutate(
        individuals: list[HeuristicWeights],
        mutation_rate: float,
        mutation_strength: float
) -> list[HeuristicWeights]:

    for individual in individuals:
        for field in fields(individual):
            if random.random() < mutation_rate:
                weight = getattr(individual, field.name)

                max_delta = max(
                    1,
                    round(abs(weight) * mutation_strength)
                )

                delta = random.randint(-max_delta, max_delta)

                setattr(
                    individual,
                    field.name,
                    max(1, weight + delta)
                )

    return individuals
