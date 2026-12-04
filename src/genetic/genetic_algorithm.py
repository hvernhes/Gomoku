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
import json
from pathlib import Path
from src.ai.weights import generate_weights
from src.genetic.crossover import create_next_generation
from src.genetic.evaluation import fitness
from src.genetic.initialisation import generate_population
from src.genetic.selection import select_bests
from src.genetic.mutation import mutate
from src.genetic.save import save_bests

POPULATION_SIZE = 50
EPOCHS = 100

MUTATION_RATE = 0.2
MUTATION_STRENGTH = 0.2


def train():

    individuals = generate_population(POPULATION_SIZE)
    reference = generate_weights()
    opponents = generate_population(2) + [reference]

    results = []
    results_path = Path("results/training_results_6.json")
    results_path.parent.mkdir(parents=True, exist_ok=True)

    for generation in range(EPOCHS):
        print(f"Generation = {generation + 1}")

        strengths = [
            fitness(individual, opponents)
            for individual in individuals
        ]
        print(strengths)
        best_score = max(strengths)
        print(f"Generation {generation + 1}: best fitness = {best_score}")

        generation_results = save_bests(
            individuals,
            strengths,
            generation + 1
        )
        results.append(generation_results)
        with results_path.open("w") as file:
            json.dump(results, file, indent=4)

        bests = select_bests(individuals, strengths)
        individuals = create_next_generation(bests, POPULATION_SIZE)

        individuals = mutate(
            individuals,
            MUTATION_RATE,
            MUTATION_STRENGTH
        )


if __name__ == "__main__":
    train()
