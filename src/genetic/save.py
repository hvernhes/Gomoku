import json
from dataclasses import asdict
from pathlib import Path
from src.ai.weights import HeuristicWeights


def save_bests(
    individuals: list[HeuristicWeights],
    strengths: list[float],
    generation: int,
    number_of_bests: int = 3,
) -> dict:

    best_indices = sorted(
        range(len(strengths)),
        key=lambda index: strengths[index],
        reverse=True
    )[:number_of_bests]

    bests = []

    for index in best_indices:
        bests.append({
            "fitness": strengths[index],
            "weights": asdict(individuals[index])
        })

    return {
        "generation": generation,
        "bests": bests
    }