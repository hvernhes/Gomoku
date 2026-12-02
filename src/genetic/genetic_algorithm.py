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
from src.ai.weights import generate_weights
from src.genetic.crossover import create_next_generation
from src.genetic.evaluation import fitness
from src.genetic.initialisation import generate_population
from src.genetic.selection import select_bests


POPULATION_SIZE = 10
EPOCHS = 5


def train():

    print("TRAIN!")

    individuals = generate_population(POPULATION_SIZE)
    reference = generate_weights()
    opponents = generate_population(2) + [reference]

    for generation in range(EPOCHS):

        strengths = [
            fitness(individual, opponents)
            for individual in individuals
        ]
        print(strengths)
        best_score = max(strengths)
        print(f"Generation {generation + 1}: best fitness = {best_score}")

        bests = select_bests(individuals, strengths)

        individuals = create_next_generation(bests)


if __name__ == "__main__":
    train()
