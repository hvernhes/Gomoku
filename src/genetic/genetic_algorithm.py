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
from pathlib import Path
from src.ai.weights import (
    generate_original,
    generate_reference
)
from src.genetic.crossover import create_next_generation
from src.genetic.evaluate import evaluate_against_fixed
from src.genetic.evaluation import fitness
from src.genetic.initialisation import (
    generate_population,
    generate_opponents
)
from src.genetic.selection import select_bests
from src.genetic.mutation import mutate
from src.genetic.save import save_bests

POPULATION_SIZE = 50
EPOCHS = 100

MUTATION_RATE = 0.2
MUTATION_STRENGTH = 0.2

SELECTION_RATE = 0.5

ELITE_COUNT = 3


def train():

    individuals = generate_population(POPULATION_SIZE)
    reference = generate_reference()
    original = generate_original()
    fixed_opponents = {
        "reference": copy.deepcopy(reference),
        "original": copy.deepcopy(original)
    }
    opponent_archive = []

    results = []
    results_path = Path("results/training_results.json")
    results_path.parent.mkdir(parents=True, exist_ok=True)

    fixed_results = []
    fixed_results_path = Path("results/fixed_evaluation.json")

    for generation in range(EPOCHS):
        opponents = generate_opponents(
            reference,
            opponent_archive
        )

        strengths = [
            fitness(individual, opponents)
            for individual in individuals
        ]
        best_index = strengths.index(max(strengths))
        best_individual = individuals[best_index]

        evaluation = evaluate_against_fixed(
            best_individual,
            fixed_opponents
        )
        fixed_results.append({
            "generation": generation + 1,
            "results": evaluation
        })
        with fixed_results_path.open("w") as file:
            json.dump(fixed_results, file, indent=4)

        generation_results = save_bests(
            individuals,
            strengths,
            generation + 1
        )
        results.append(generation_results)
        with results_path.open("w") as file:
            json.dump(results, file, indent=4)

        bests = select_bests(
            individuals,
            strengths,
            SELECTION_RATE
        )
        opponent_archive.extend(copy.deepcopy(bests[:2]))
        opponent_archive = opponent_archive[-10:]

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


if __name__ == "__main__":
    train()
