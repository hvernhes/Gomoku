"""Analysis of one position with the real search of the game.

The tool asks the Searcher (C++) the same question as the game: the best move
of the player to move, with the settings of gomoku.conf (weights, radius,
top-K) and a chosen depth. What is shown is what the Searcher reports: the
moves it was given at the root, the score it returned for each of them
(root_scores) and its counters (nodes, evaluations). The search is neither
modified nor copied.

To explain why a move was sent to the search (or not), the order of the
candidate moves is computed with the same C++ functions as the search
(candidate_cells, order_moves, score_move) and compared with what the
Searcher really did.
"""
import time
from dataclasses import dataclass, field

import ai_engine

from src.game.Board import Board
from src.game.Cell import Cell

# Score of a win in the search (cpp/include/search.hpp): a win found with
# `depth` levels left is worth WIN_SCORE + depth.
WIN_SCORE = 1_000_000
INFINITY = float("inf")
NO_TOP_K = (0, 0, 0)


@dataclass
class RootMove:
    cell: tuple[int, int]
    score: float        # value returned by the search for this move
    exact: bool         # False: the search only proved "value <= score"
    order_rank: int     # place in the order of the candidates (1 = tried first)
    order_score: int    # the score that sorts the candidates before the search


@dataclass
class Analysis:
    depth: int
    radius: int
    top_k: tuple[int, int, int]        # (start, step, floor) ; (0, 0, 0): no limit
    limit: int                         # moves the root may try (0 = no limit)
    exact_scores: bool                 # every move searched again, full window
    candidates: list[tuple[int, int]]  # cells around the stones, before legality
    illegal: list[tuple[int, int]]     # candidates that are not legal moves
    moves: list[RootMove]              # moves sent to the search, in order tried
    not_sent: list[RootMove]           # legal candidates beyond the limit
    best: tuple[int, int] | None       # the move the search chooses
    nodes: int
    evaluations: int
    seconds: float
    exact_seconds: float = 0.0
    follows_the_order: bool = True     # the search tried the moves in the order
    # Order rank and score of every legal candidate, tried or not.
    order: dict = field(default_factory=dict)


def root_limit(
        top_k: tuple[int, int, int]
) -> int:
    """Moves that the root may try: K of layer 0, as in the search (never below
    1 once a limit is set). 0 means no limit."""

    start, _, floor = top_k
    if start <= 0:
        return 0

    return max(1, max(floor, start))


def make_searcher(
        weights: ai_engine.HeuristicWeights,
        radius: int,
        top_k: tuple[int, int, int]
) -> ai_engine.Searcher:

    return ai_engine.Searcher(weights, radius, top_k=ai_engine.TopK(*top_k))


def bound_flags(
        scores: list[float]
) -> list[bool]:
    """For the scores of the root moves in the order they were tried: True when
    the score is exact. The search tries each move with alpha = the best score
    so far: a move that does not beat it only proves "value <= score"."""

    flags = []
    best = -INFINITY
    for score in scores:
        flags.append(score > best)
        best = max(best, score)

    return flags


def analyse(
        board: Board,
        weights: ai_engine.HeuristicWeights,
        depth: int,
        radius: int,
        top_k: tuple[int, int, int],
        exact_scores: bool = False
) -> Analysis:
    """Analyse the position for the player to move. The board is left exactly
    as it was. exact_scores=True searches every root move again with the full
    window (the scores are then exact values; each search is a call to the
    Searcher on the position after the move, one level less)."""

    if depth < 1:
        raise ValueError("depth must be at least 1")

    core = board._core
    ai_player = board.current_player

    candidates = list(ai_engine.candidate_cells(core, radius))
    ordered = ai_engine.order_moves(core, candidates, weights)
    legal = []
    illegal = []
    order = {}
    for cell in ordered:
        if board.is_legal(Cell(*cell)):
            legal.append(cell)
            order[cell] = (len(legal), ai_engine.score_move(
                core, cell[0], cell[1], weights))
        else:
            illegal.append(cell)

    searcher = make_searcher(weights, radius, top_k)
    started = time.perf_counter()
    best_cell = board.best_move(searcher, depth)
    seconds = time.perf_counter() - started
    root_scores = searcher.root_scores()
    nodes, evaluations = searcher.stats()

    scores = [score for _, _, score in root_scores]
    exact = bound_flags(scores)
    exact_seconds = 0.0
    if exact_scores:
        started = time.perf_counter()
        scores = []
        for row, column, _ in root_scores:
            board.play(Cell(row, column))
            try:
                scores.append(searcher.score(core, depth - 1, ai_player))
            finally:
                board.undo()
        exact_seconds = time.perf_counter() - started
        exact = [True] * len(scores)

    moves = []
    for (row, column, _), score, is_exact in zip(root_scores, scores, exact):
        rank, order_score = order.get((row, column), (0, 0))
        moves.append(RootMove((row, column), score, is_exact, rank, order_score))

    sent = {move.cell for move in moves}
    not_sent = [
        RootMove(cell, 0.0, False, rank, order_score)
        for cell, (rank, order_score) in order.items()
        if cell not in sent
    ]
    # The moves the search was given are the first ones of the order.
    follows_the_order = [move.order_rank for move in moves] == sorted(
        move.order_rank for move in moves
    )

    return Analysis(
        depth,
        radius,
        top_k,
        root_limit(top_k),
        exact_scores,
        [tuple(cell) for cell in candidates],
        [tuple(cell) for cell in illegal],
        moves,
        not_sent,
        None if best_cell is None else (best_cell.row, best_cell.column),
        nodes,
        evaluations,
        seconds,
        exact_seconds,
        follows_the_order,
        order
    )


def expected_line(
        board: Board,
        weights: ai_engine.HeuristicWeights,
        depth: int,
        radius: int,
        top_k: tuple[int, int, int],
        first_move: tuple[int, int]
) -> list[tuple[int, int]]:
    """The line of play after `first_move`: at each step the Searcher is asked
    for the best reply, with one level less. The board is left as it was. It
    is a new question each time, so the line can differ from the one the
    original search had in mind."""

    searcher = make_searcher(weights, radius, top_k)
    line = [tuple(first_move)]
    played = 0
    try:
        board.play(Cell(*first_move))
        played += 1
        for remaining in range(depth - 1, 0, -1):
            if board.winner() is not None or board.is_full():
                break
            reply = board.best_move(searcher, remaining)
            if reply is None:
                break
            line.append((reply.row, reply.column))
            board.play(reply)
            played += 1
    finally:
        for _ in range(played):
            board.undo()

    return line
