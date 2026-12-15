#pragma once

# include <vector>
# include "board.hpp"
# include "weights.hpp"


// Evaluates a Board with the heuristic of evaluation.hpp (alignments,
// captures, central position), without any Python object: the search calls
// it directly on the C++ board.
//
// evaluation() takes the grid as a vector of vectors: the evaluator keeps
// one such grid and refills it (361 writes) at each call, so no memory is
// allocated for the conversion.
class Evaluator {
public:
    explicit Evaluator(const HeuristicWeights &weights);

    // Score of the position for `player`: score(player, weights) -
    // score(opponent, opponent weights), so a positive value is good for
    // `player`. The opponent weights are those of the constructor until
    // set_opponent_weights is called.
    float   evaluate(const Board &board, CellState player);

    // Other weights for the score of the opponent of `player` (the profile of
    // the human). reset_opponent_weights gives back the weights of `player`.
    void    set_opponent_weights(const HeuristicWeights &weights);
    void    reset_opponent_weights();

    const HeuristicWeights  &weights() const;
    const HeuristicWeights  &opponent_weights() const;

private:
    HeuristicWeights                weights_;
    HeuristicWeights                opponent_weights_;
    std::vector<std::vector<int>>   grid_;
};
