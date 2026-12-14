#pragma once

# include <optional>
# include <vector>
# include "board.hpp"
# include "candidates.hpp"
# include "evaluator.hpp"
# include "move_ordering.hpp"
# include "weights.hpp"


// Score of a win: much greater than any evaluation score.
inline constexpr double WIN_SCORE = 1'000'000;

// The evaluation is bounded so that a real win always beats it and so that
// min / max stay reliable (the heuristic may return huge or nan values).
inline constexpr double EVALUATION_LIMIT = WIN_SCORE / 2;


struct SearchStats {
    long    nodes = 0;          // calls of minimax (like the Python counter)
    long    evaluations = 0;    // positions given to the evaluation
};


// Score returned by minimax for one move of the root, in the order tried.
struct RootScore {
    Coordinate  cell;
    double      score;
};


// The moves of a node, one by one and in order: first the candidates (sorted);
// if none of them is legal, every free cell (sorted) so that a list of
// candidates that are all forbidden is not taken for "no move". The legality
// is tested only when the next move is asked (it is expensive: double-three),
// and the board must be as it was between two calls.
// `limit` caps the number of moves given (the best ones, in the sorted order);
// 0 means no cap. Only legal moves are counted, so the fallback above is
// untouched: it can only happen when no move was given at all.
class MoveSource {
public:
    MoveSource(
        Board &board,
        int radius,
        const HeuristicWeights &weights,
        int limit = 0
    );

    // Next legal move; false when there is none left.
    bool    next(Coordinate &cell);

private:
    Board                   &board_;
    const HeuristicWeights  &weights_;
    CellList                moves_;
    int                     index_ = 0;
    int                     limit_;
    int                     given_ = 0;
    bool                    found_ = false;
    bool                    fallback_ = false;
};


// How many moves a node may explore (the "top-K" of the course):
// K = max(floor, start - step * layer), where layer is the number of moves
// played since the root. start = 0 means no cap (the full search); step = 0
// means a constant K.
struct TopK {
    int     start = 0;
    int     step = 0;
    int     floor = 0;
};


// Minimax with alpha-beta pruning: chooses the move of the current player.
class Searcher {
public:
    // The search is deterministic: for equal scores it keeps the first move
    // in the order of the sort. capture_difference replaces the heuristic by
    // "captures of the player minus captures of the opponent", to test the
    // search independently of the heuristic.
    Searcher(
        const HeuristicWeights &weights,
        int radius = CANDIDATE_RADIUS,
        bool capture_difference = false,
        TopK top_k = TopK()
    );

    // Best move of the current player, or nothing if he has no legal move.
    // The board is left exactly as it was. Throws std::invalid_argument if
    // depth < 1.
    std::optional<Coordinate>   best_move(Board &board, int depth);

    // Score of the current position for `ai_player`, exploring `depth` more
    // moves, with the full window (the AI maximizes, the opponent minimizes).
    double  score(Board &board, int depth, CellState ai_player);

    // Other weights for the opponent of the side that is searching (see
    // Evaluator). The order of the moves keeps using the weights given to the
    // constructor: only the score of the leaves changes.
    void    set_opponent_weights(const HeuristicWeights &weights);
    void    reset_opponent_weights();

    const SearchStats               &stats() const;
    const std::vector<RootScore>    &root_scores() const;

private:
    double  minimax(
                Board &board,
                int depth,
                CellState ai_player,
                double alpha,
                double beta
            );
    double  evaluate(const Board &board, CellState ai_player);
    int     moves_limit(int layer) const;

    Evaluator               evaluator_;
    int                     radius_;
    bool                    capture_difference_;
    TopK                    top_k_;
    int                     root_depth_ = 0;    // depth asked at the root
    SearchStats             stats_;
    std::vector<RootScore>  root_scores_;
};
