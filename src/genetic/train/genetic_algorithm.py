# Initialisation
#    Tu generes aleatoirement une population de 50 individus, par exemple.
# Evaluation (Fitness)
#    Chaque individu correspond a une IA. Tu mesures ses performances en faisant jouer plusieurs parties.
# Selection
#    Tu selectionnes les individus les plus performant pour devenir les parents de la generation suivante.
# Croisement (Crossover)
#    Tu combines les poids de deux parents pour creer un nouvel individu.
# Mutation
#    Tu modifies aleatoirement quelques poids pour introduire de nouvelles possibilites.
import copy
import json
import time
from datetime import datetime
from dataclasses import asdict
from pathlib import Path
from src.genetic.weights import (
    generate_reference,
    HeuristicWeights
)
from src.genetic.train.crossover import create_next_generation
from src.genetic.train.evaluation import fitness
from src.genetic.train.initialisation import (
    generate_population,
    generate_opponents
)
from src.genetic.train.mutation import mutate
from src.genetic.train.selection import select_bests


POPULATION_SIZE = 30
EPOCHS = 60

MUTATION_RATE = 0.2
MUTATION_STRENGTH = 0.2

SELECTION_RATE = 0.5
ELITE_COUNT = 3

RESULTS_PATH = Path("src/genetic/results/final_weights.json")

SCENARIOS_FILE = "src/genetic/train/scenarios.txt"


def _get_row(
        line: str
) -> list[int]:

    cell_values = {
        ".": 0,
        "X": 1,
        "O": 2
    }

    row = [cell_values[cell] for cell in line.split()]

    return row


def get_starting_grids(
) -> list[list[list[int]]]:

    grids: list[list[list[int]]] = []
    grid: list[list[int]] = []

    scenarios_path = Path(SCENARIOS_FILE)
    with scenarios_path.open() as file:
        for line in file:
            if not line.strip():
                grids.append(grid)
                grid = []
            else:
                grid.append(_get_row(line))

        grids.append(grid)

    return grids


def display_generation(
    generation: int,
    best_fitness: float,
    average_fitness: float,
    historical_fitness: float,
) -> None:

    print(
        f"Generation {generation}/{EPOCHS}\t| "
        f"Best: {best_fitness:.3f}\t| "
        f"Average: {average_fitness:.3f}\t| "
        f"Historical best: {historical_fitness:.3f}"
    )


def update_opponent_archive(
    opponent_archive: list[HeuristicWeights],
    bests: list[HeuristicWeights],
) -> None:

    opponent_archive.extend(copy.deepcopy(bests[:2]))
    opponent_archive[:] = opponent_archive[-10:]


def save_final_results(
        final_bests: list[tuple[float, HeuristicWeights]],
        best_historical_fitness: float,
        best_historical: HeuristicWeights | None = None
) -> None:

    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)

    results = {
        "best_historical": {
            "fitness": best_historical_fitness,
            "weights": asdict(best_historical),
        },
        "top_3_final": [
            {
                "fitness": strength,
                "weights": asdict(individual),
            }
            for strength, individual in final_bests
        ],
    }

    with RESULTS_PATH.open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)


def print_final_results(
        final_bests: list[tuple[float, HeuristicWeights]],
        best_historical_fitness: float
) -> None:

    print(f"\nTraining completed!")
    print(f"Historical best: {best_historical_fitness:.3f}")
    print("Top 3 individuals from final generation:")
    for rank, (strength, _) in enumerate(final_bests, start=1):
        print(f"{rank}. Fitness: {strength:.3f}")
    print(f"\nWeights saved to: {RESULTS_PATH}")


def main(
) -> None:

    individuals = generate_population(POPULATION_SIZE)
    reference = generate_reference()

    opponent_archive = []

    best_historical = None
    best_historical_fitness = -1.0

    grids = get_starting_grids()

    training_start = time.perf_counter()
    for generation in range(1, EPOCHS + 1):
        generation_start = time.perf_counter()
        opponents = generate_opponents(
            reference,
            opponent_archive
        )

        strengths = [
            fitness(individual, opponents, grids)
            for individual in individuals
        ]

        best_index = strengths.index(max(strengths))
        best_individual = individuals[best_index]
        best_fitness = strengths[best_index]
        average_fitness = sum(strengths) / len(strengths)

        if best_fitness >= best_historical_fitness:
            best_historical = copy.deepcopy(best_individual)
            best_historical_fitness = best_fitness

        display_generation(
            generation,
            best_fitness,
            average_fitness,
            best_historical_fitness,
        )

        now = time.perf_counter()
        print(
            f"   time: {now - generation_start:.0f}s | "
            f"total: {now - training_start:.0f}s | "
            f"at {datetime.now():%H:%M:%S}"
        )

        ranked = sorted(
            zip(strengths, individuals),
            key=lambda item: item[0],
            reverse=True,
        )

        if generation == EPOCHS:
            break

        bests = select_bests(
            individuals,
            strengths,
            SELECTION_RATE
        )

        update_opponent_archive(opponent_archive, bests)
        individuals = create_next_generation(
            bests,
            POPULATION_SIZE,
            ELITE_COUNT
        )

        mutate(
            individuals[ELITE_COUNT:],
            MUTATION_RATE,
            MUTATION_STRENGTH
        )

    final_bests = ranked[:3]

    save_final_results(
        final_bests,
        best_historical_fitness,
        best_historical
    )
    print_final_results(
        final_bests,
        best_historical_fitness
    )


if __name__ == "__main__":
    main()
