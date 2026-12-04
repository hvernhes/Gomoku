import random
from dataclasses import fields
from src.ai.weights import HeuristicWeights


def mutate(
        individuals: list[HeuristicWeights],
        mutation_rate: float,
        mutation_strenght: float
) -> list[HeuristicWeights]:

    for individual in individuals:
        for field in fields(individual):
            if random.random() < mutation_rate:
                weight = getattr(individual, field.name)

                variation = random.uniform(
                    -mutation_strenght,
                    mutation_strenght
                )

                setattr(
                    individual,
                    field.name,
                    max(0, round(weight * (1 + variation)))
                )

    return individuals