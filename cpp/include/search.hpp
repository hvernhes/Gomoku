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
class MoveSource {
public:
    MoveSource(Board &board, int radius, const HeuristicWeights &weights);

    // Next legal move; false when there is none left.
    bool    next(Coordinate &cell);

private:
    Board                   &board_;
    const HeuristicWeights  &weights_;
    CellList                moves_;
    int                     index_ = 0;
    bool                    found_ = false;
    bool                    fallback_ = false;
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
        bool capture_difference = false
    );

    // Best move of the current player, or nothing if he has no legal move.
    // The board is left exactly as it was. Throws std::invalid_argument if
    // depth < 1.
    std::optional<Coordinate>   best_move(Board &board, int depth);

    // Score of the current position for `ai_player`, exploring `depth` more
    // moves, with the full window (the AI maximizes, the opponent minimizes).
    double  score(Board &board, int depth, CellState ai_player);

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

    Evaluator               evaluator_;
    int                     radius_;
    bool                    capture_difference_;
    SearchStats             stats_;
    std::vector<RootScore>  root_scores_;
};
