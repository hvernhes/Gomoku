import random
from dataclasses import fields
from src.ai.weights import HeuristicWeights


def crossover(
        parent_a: HeuristicWeights,
        parent_b: HeuristicWeights
) -> HeuristicWeights:

    child = {}

    for field in fields(HeuristicWeights):
        if random.random() < 0.5:
            child[field.name] = getattr(parent_a, field.name)
        else:
            child[field.name] = getattr(parent_b, field.name)

    return HeuristicWeights(**child)


def create_next_generation(
        bests: list[HeuristicWeights],
        population_size: int,
        elite_count: int
) -> list[HeuristicWeights]:

    next_generation = bests[:elite_count].copy()

    while len(next_generation) < population_size:
        parent_a, parent_b = random.sample(bests, 2)
        child = crossover(parent_a, parent_b)
        next_generation.append(child)

    return next_generation
