import ai_engine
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
    captures: list[int],
    player1: HeuristicWeights,
    player2: HeuristicWeights
) -> str:

    board = ai_engine.Board(_flat_grid(grid), captures)

    config = ai_engine.load_config("gomoku.conf")
    searchers = {
        ai_engine.CellState.BLACK: ai_engine.Searcher(
            convert_weights(player1),
            top_k=ai_engine.TopK(
                start=config.top_k_start,
                step=config.top_k_step,
                floor=config.top_k_floor
            )
        ),
        ai_engine.CellState.WHITE: ai_engine.Searcher(
            convert_weights(player2),
            top_k=ai_engine.TopK(
                start=config.top_k_start,
                step=config.top_k_step,
                floor=config.top_k_floor
            )
        ),
    }
    while not board.is_full():
        player = board.current_player

        move = searchers[player].best_move(board, 2)
        if move is None:
            break

        board.play(*move)
    
        winner = board.winner()
        if winner == int(ai_engine.CellState.BLACK):
            return "player1"

        elif winner == int(ai_engine.CellState.WHITE):
            return "player2"

    return "draw"
