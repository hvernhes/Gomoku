import sys
from pathlib import Path
from src.genetic.evaluate.confrontation import play_game
from src.genetic.evaluate.get_scenarios_information import (
    get_starting_captures,
    get_starting_grids
)
from src.genetic.evaluate.initialisation import (
    generate_current_ai,
    generate_original_ai
)


SCENARIOS_GRID_FILE = "src/genetic/evaluate/scenarios_grid.txt"
SCENARIOS_CAPTURES_FILE = "src/genetic/evaluate/scenarios_captures.txt"


def main(
        scenarios_grid_file: Path,
        scenarios_captures_file: Path
) -> int:

    trained_ai = generate_current_ai()
    original_ai = generate_original_ai()

    grids = get_starting_grids(scenarios_grid_file)
    captures = get_starting_captures(scenarios_captures_file)
    if len(grids) != len(captures):
        print("The number of grids and captures must match.")
        return 1

    wins = 0
    total_games = 0
    for scenario_grid, scenario_capture in zip(grids, captures):

        result = play_game(scenario_grid, scenario_capture, trained_ai, original_ai)
        if result == "player1":
            wins += 1
        total_games += 1

        result = play_game(scenario_grid, scenario_capture, original_ai, trained_ai)
        if result == "player2":
            wins += 1
        total_games += 1

    if total_games == 0:
        print("No games were played.")
        return 1

    print(f"Percentage of victory: {wins * 100 / total_games}%")

    return 0


if __name__ == "__main__":
    sys.exit(main(Path(SCENARIOS_GRID_FILE), Path(SCENARIOS_CAPTURES_FILE)))
