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


                factor = random.uniform(
                    1 - mutation_strength,
                    1 + mutation_strength
                )
                new_weight = round(weight * factor)

                setattr(
                    individual,
                    field.name,
                    max(1, new_weight)
                )

    return individuals
