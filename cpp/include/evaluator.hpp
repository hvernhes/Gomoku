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

    // Score of the position for `player`: score(player) - score(opponent),
    // so a positive value is good for `player`.
    float   evaluate(const Board &board, CellState player);

    const HeuristicWeights  &weights() const;

private:
    HeuristicWeights                weights_;
    std::vector<std::vector<int>>   grid_;
};
