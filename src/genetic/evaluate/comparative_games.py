import sys
from copy import deepcopy
from pathlib import Path
from src.genetic.evaluate.confrontation import play_game
from src.genetic.evaluate.get_scenarios_information import (
    get_starting_captures,
    get_starting_grids
)
from src.genetic.evaluate.initialisation import (
    generate_current_ai,
    generate_opponent,
    generate_original_ai
)
from src.genetic.evaluate.plots import (
    plot_head_to_head_results,
    plot_opponent_results
)


SCENARIOS_GRID_FILE = "src/genetic/evaluate/scenarios_grid.txt"
SCENARIOS_CAPTURES_FILE = "src/genetic/evaluate/scenarios_captures.txt"


def main(
        scenarios_grid_file: Path,
        scenarios_captures_file: Path
) -> int:

    trained_ai = generate_current_ai()
    original_ai = generate_original_ai()
    opponent = generate_opponent()

    grids = get_starting_grids(scenarios_grid_file)
    captures = get_starting_captures(scenarios_captures_file)
    if len(grids) != len(captures):
        print("The number of grids and captures must match.")
        return 1

    wins = 0
    losses = 0
    draws = 0
    for scenario_grid, scenario_capture in zip(grids, captures):

        result = play_game(deepcopy(scenario_grid), deepcopy(scenario_capture), trained_ai, original_ai)
        if result == "player1":
            wins += 1
        elif result == "player2":
            losses += 1
        else:
            draws += 1

        result = play_game(deepcopy(scenario_grid), deepcopy(scenario_capture), original_ai, trained_ai)
        if result == "player2":
            wins += 1
        elif result == "player1":
            losses += 1
        else:
            draws += 1

    if wins + losses + draws == 0:
        print("No games were played.")
        return 1

    print(f"Percentage of victory: {wins * 100 / (wins + losses + draws)}%")
    plot_head_to_head_results(wins, losses, draws)

    wins_trained = 0
    wins_original = 0
    for scenario_grid, scenario_capture in zip(grids, captures):

        result_against_opponent = play_game(deepcopy(scenario_grid), deepcopy(scenario_capture), trained_ai, opponent)
        if result_against_opponent == "player1":
            wins_trained += 1

        result_against_opponent = play_game(deepcopy(scenario_grid), deepcopy(scenario_capture), original_ai, opponent)
        if result_against_opponent == "player1":
            wins_original += 1

    print(f"Games win by trained AI: {wins_trained}")
    print(f"Games win by original AI: {wins_original}")
    plot_opponent_results(wins_trained, wins_original)

    return 0


if __name__ == "__main__":
    sys.exit(main(Path(SCENARIOS_GRID_FILE), Path(SCENARIOS_CAPTURES_FILE)))
