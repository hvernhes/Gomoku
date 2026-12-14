#include <algorithm>
#include <limits>
#include <stdexcept>
#include "search.hpp"


namespace {

constexpr double    INFINITY_SCORE = std::numeric_limits<double>::infinity();


// Plays a move for the lifetime of the object, then takes it back. The board
// is restored even if the search throws.
class PlayedMove {
public:
    PlayedMove(Board &board, Coordinate cell) : board_(board) {
        board_.play_unchecked(cell.row, cell.column);
    }

    ~PlayedMove() {
        board_.undo();
    }

    PlayedMove(const PlayedMove &) = delete;
    PlayedMove &operator=(const PlayedMove &) = delete;

private:
    Board   &board_;
};

}  // namespace


MoveSource::MoveSource(
    Board &board,
    int radius,
    const HeuristicWeights &weights,
    int limit
)
    : board_(board),
      weights_(weights),
      moves_(candidate_cells(board, radius)),
      limit_(limit)
{
    order_moves(board_, moves_, weights_);
}


bool    MoveSource::next(Coordinate &cell) {
    if (limit_ > 0 && given_ >= limit_) {
        return false;
    }

    while (true) {
        while (index_ < moves_.count) {
            const Coordinate    candidate = moves_.cells[index_++];

            if (board_.is_legal(candidate.row, candidate.column)) {
                found_ = true;
                ++given_;
                cell = candidate;
                return true;
            }
        }

        if (found_ || fallback_) {
            return false;
        }

        // No legal candidate: try every free cell, row by row, then sorted.
        fallback_ = true;
        moves_ = CellList();
        for (int row = 0; row < NUMBER_OF_CELLS; ++row) {
            for (int column = 0; column < NUMBER_OF_CELLS; ++column) {
                if (board_.cell_state(row, column) == EMPTY) {
                    moves_.push_back(row, column);
                }
            }
        }
        order_moves(board_, moves_, weights_);
        index_ = 0;
    }
}


Searcher::Searcher(
    const HeuristicWeights &weights,
    int radius,
    bool capture_difference,
    TopK top_k
)
    : evaluator_(weights),
      radius_(radius),
      capture_difference_(capture_difference),
      top_k_(top_k)
{
}


// K for a node `layer` moves below the root; 0 = explore every move. Never
// below 1 once a cap is set, so a badly tuned file cannot turn the cap off
// (a result of 0 would mean "no limit") or leave a node without any move.
int     Searcher::moves_limit(int layer) const {
    if (top_k_.start <= 0) {
        return 0;
    }

    const int   k = std::max(top_k_.floor, top_k_.start - top_k_.step * layer);

    return std::max(1, k);
}


double  Searcher::evaluate(const Board &board, CellState ai_player) {
    double  score;

    stats_.evaluations++;
    if (capture_difference_) {
        score = board.captures(ai_player) - board.captures(opponent_of(ai_player));
    }
    else {
        score = evaluator_.evaluate(board, ai_player);
        if (score != score) {
            score = 0.0;
        }
    }
    return std::max(-EVALUATION_LIMIT, std::min(EVALUATION_LIMIT, score));
}


double  Searcher::minimax(
    Board &board,
    int depth,
    CellState ai_player,
    double alpha,
    double beta
) {
    stats_.nodes++;

    // Terminal positions: exact scores. The remaining depth is added to
    // prefer a close win (and to delay a defeat).
    const CellState winner = board.winner();

    if (winner != EMPTY) {
        return winner == ai_player ? WIN_SCORE + depth : -(WIN_SCORE + depth);
    }
    if (board.is_full()) {
        return 0;
    }

    // Depth limit: estimate instead of going on.
    if (depth == 0) {
        return evaluate(board, ai_player);
    }

    const bool  maximizing = board.current_player() == ai_player;
    double      best = maximizing ? -INFINITY_SCORE : INFINITY_SCORE;
    bool        tried = false;
    MoveSource  moves(
        board, radius_, evaluator_.weights(),
        moves_limit(root_depth_ - depth)
    );
    Coordinate  cell;

    while (moves.next(cell)) {
        tried = true;

        double  score;
        {
            PlayedMove  played(board, cell);

            score = minimax(board, depth - 1, ai_player, alpha, beta);
        }

        if (maximizing) {
            best = std::max(best, score);
            alpha = std::max(alpha, best);
        }
        else {
            best = std::min(best, score);
            beta = std::min(beta, best);
        }
        // The rest of the node cannot change the decision any more: cut.
        if (beta <= alpha) {
            break;
        }
    }

    // No legal move although the game is not over (almost impossible):
    // estimate the position instead of returning infinity.
    if (!tried) {
        return evaluate(board, ai_player);
    }

    return best;
}


std::optional<Coordinate>   Searcher::best_move(Board &board, int depth) {
    if (depth < 1) {
        throw std::invalid_argument("depth must be at least 1");
    }

    stats_ = SearchStats();
    root_scores_.clear();
    root_depth_ = depth;

    const CellState             ai_player = board.current_player();
    double                      alpha = -INFINITY_SCORE;
    double                      best_score = -INFINITY_SCORE;
    std::optional<Coordinate>   best;
    MoveSource                  moves(
        board, radius_, evaluator_.weights(), moves_limit(0)
    );
    Coordinate                  cell;

    while (moves.next(cell)) {
        double  score;
        {
            PlayedMove  played(board, cell);

            score = minimax(board, depth - 1, ai_player, alpha, INFINITY_SCORE);
        }
        root_scores_.push_back({cell, score});

        if (score > best_score) {
            best_score = score;
            best = cell;
            alpha = best_score;
        }
    }

    return best;
}


double  Searcher::score(Board &board, int depth, CellState ai_player) {
    stats_ = SearchStats();
    root_depth_ = depth;

    return minimax(board, depth, ai_player, -INFINITY_SCORE, INFINITY_SCORE);
}


void    Searcher::set_opponent_weights(const HeuristicWeights &weights) {
    evaluator_.set_opponent_weights(weights);
}


void    Searcher::reset_opponent_weights() {
    evaluator_.reset_opponent_weights();
}


const SearchStats   &Searcher::stats() const {
    return stats_;
}


const std::vector<RootScore>    &Searcher::root_scores() const {
    return root_scores_;
}
