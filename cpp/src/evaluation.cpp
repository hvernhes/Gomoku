#include "evaluation.hpp"


int evaluate_alignments(std::vector<Alignment> &alignments, const HeuristicWeights &weights) {

    int score = 0;

    for (const auto &alignment : alignments) {
        if (alignment.cells.size() >= 5 && alignment.broken == false) {
            score += weights.five_open_stones;
        }

        else if (alignment.cells.size() >= 4) {
            if (alignment.free == 2 && alignment.broken == false) {
                score += weights.four_open_stones;
            }
            else if (alignment.free == 1 || alignment.broken == true || alignment.cells.size() >= 5) {
                score += weights.four_half_blocked_stones;
            }
            else {
                score += weights.four_blocked_stones;
            }
        }

        else if (alignment.cells.size() == 3) {
            if (alignment.free == 2) {
                score += weights.three_open_stones;
            }
            else if (alignment.free == 1) {
                score += weights.three_half_blocked_stones;
            }
            else {
                score += weights.three_blocked_stones;

            }
        }
    }

    return (score);
}
