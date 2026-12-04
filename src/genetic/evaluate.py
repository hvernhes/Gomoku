from src.genetic.evaluation import play_game
from src.ai.weights import (
    HeuristicWeights
)


def evaluate_against_fixed(
    individual: HeuristicWeights,
    fixed_opponents: dict[str, HeuristicWeights],
    number_of_pairs: int = 1
) -> dict:

    results = {}

    for name, opponent in fixed_opponents.items():
        wins = 0
        draws = 0
        losses = 0

        for _ in range(number_of_pairs):
            # L'individu joue BLACK (player1)
            result = play_game(individual, opponent)

            if result == "player1":
                wins += 1
            elif result == "draw":
                draws += 1
            else:
                losses += 1

            # L'individu joue WHITE (player2)
            result = play_game(opponent, individual)

            if result == "player2":
                wins += 1
            elif result == "draw":
                draws += 1
            else:
                losses += 1

        total = wins + draws + losses

        results[name] = {
            "wins": wins,
            "draws": draws,
            "losses": losses,
            "score": (wins + 0.5 * draws) / total
        }

    return results