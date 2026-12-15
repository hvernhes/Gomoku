import ai_engine
from copy import deepcopy
from src.genetic.weights import (
    convert_weights,
    HeuristicWeights
)


def _flat_grid(
        grid: list[list[int]]
) -> list[int]:

    return [cell for row in grid for cell in row]


def play_game(
    grid: list[list[int]],
    player1: HeuristicWeights,
    player2: HeuristicWeights,
) -> str:

    board = ai_engine.Board(_flat_grid(grid), [0, 0, 0])

    searchers = {
        ai_engine.CellState.BLACK: ai_engine.Searcher(
            convert_weights(player1),
            top_k=ai_engine.TopK(start=8, step=1, floor=4)
        ),
        ai_engine.CellState.WHITE: ai_engine.Searcher(
            convert_weights(player2),
            top_k=ai_engine.TopK(start=8, step=1, floor=4)
        ),
    }
    while not board.is_full():
        player = board.current_player

        move = searchers[player].best_move(board, 4)
        if move is None:
            break

        board.play(*move)
    
        winner = board.winner()
        if winner == int(ai_engine.CellState.BLACK):
            return "player1"

        elif winner == int(ai_engine.CellState.WHITE):
            return "player2"

    return "draw"


def fitness(
        individual: HeuristicWeights,
        opponents: list[HeuristicWeights],
        grids: list[list[int]]
) -> float:

    wins = 0
    draws = 0
    total_games = 0

    for opponent in opponents:
        for scenario in grids:

            result = play_game(deepcopy(scenario), individual, opponent)
            if result == "player1":
                wins += 1
            elif result == "draw":
                draws += 1
            total_games += 1

            result = play_game(deepcopy(scenario), opponent, individual)
            if result == "player2":
                wins += 1
            elif result == "draw":
                draws += 1
            total_games += 1

    return (wins + 0.5 * draws) / total_games
