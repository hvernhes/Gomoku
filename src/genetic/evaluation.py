import ai_engine
from src.ai.weights import (
    HeuristicWeights,
    convert_weights
)


def play_game(
    player1: HeuristicWeights,
    player2: HeuristicWeights,
) -> str:

    board = ai_engine.Board()
    top_k = ai_engine.TopK(
        start=8,
        step=1,
        floor=4
    )

    searchers = {
        ai_engine.CellState.BLACK: ai_engine.Searcher(
            convert_weights(player1),
            top_k=top_k
        ),
        ai_engine.CellState.WHITE: ai_engine.Searcher(
            convert_weights(player2),
            top_k=top_k
        ),
    }
    while not board.is_full():
        player = board.current_player
        searcher = searchers[player]

        move = searcher.best_move(board, 6)
        if move is None:
            break

        row, column = move
        board.play(row, column)
    
        winner = board.winner()
        if winner == int(ai_engine.CellState.BLACK):
            return "loss"

        elif winner == int(ai_engine.CellState.WHITE):
            return "win"

    return "draw"


def fitness(
        individual: HeuristicWeights,
        opponents: list[HeuristicWeights],
        number_of_games: int = 5
) -> float:

    wins = 0
    draws = 0
    losses = 0

    for opponent in opponents:
        for _ in range(number_of_games):
            result = play_game(opponent, individual)
            if result == "win":
                wins += 1
            elif result == "draw":
                draws += 1
            else:
                losses += 1

    total_games = wins + draws + losses

    return (wins + 0.5 * draws) / total_games
