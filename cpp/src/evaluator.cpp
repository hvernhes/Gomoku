#include <array>
#include "evaluator.hpp"
#include "evaluation.hpp"


Evaluator::Evaluator(const HeuristicWeights &weights)
    : weights_(weights),
      opponent_weights_(weights),
      grid_(NUMBER_OF_CELLS, std::vector<int>(NUMBER_OF_CELLS))
{
}


float   Evaluator::evaluate(const Board &board, CellState player) {
    for (int row = 0; row < NUMBER_OF_CELLS; ++row) {
        for (int column = 0; column < NUMBER_OF_CELLS; ++column) {
            grid_[row][column] = board.cell_state(row, column);
        }
    }

    // Same order as the captures given by the Python adapter: [black, white].
    const std::array<int, 2>    captures = {
        board.captures(BLACK),
        board.captures(WHITE)
    };

    return evaluation(grid_, weights_, opponent_weights_, captures, player);
}


void    Evaluator::set_opponent_weights(const HeuristicWeights &weights) {
    opponent_weights_ = weights;
}


void    Evaluator::reset_opponent_weights() {
    opponent_weights_ = weights_;
}


const HeuristicWeights  &Evaluator::weights() const {
    return weights_;
}


const HeuristicWeights  &Evaluator::opponent_weights() const {
    return opponent_weights_;
}
