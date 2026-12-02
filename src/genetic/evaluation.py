from src.ai.minimax import best_move
from src.ai.weights import HeuristicWeights
from src.game.Board import Board
from board import BLACK


def play_game(
        player1: HeuristicWeights,
        player2: HeuristicWeights
) -> str:

    board = Board()

    while not board.is_full():
        player = board.current_player

        if player == BLACK:
            weights = player1
        else:
            weights = player2

        cell = best_move(board, weights)
        board.play(cell)

        winner = board.winner()
        if winner == 1:
            return "loss"
        elif winner == 2:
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
    print(f"Total games: {total_games}, wins: {wins}, losses: {losses}, draws: {draws}")

    print(f"Fitness score: {(wins + 0.5 * draws) / total_games}")
    return (wins + 0.5 * draws) / total_games
