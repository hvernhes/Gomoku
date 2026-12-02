#include "evaluation.hpp"
#include "alignments.hpp"
#include "captures.hpp"
#include "central_position.hpp"


int evaluate_alignments(
    const std::vector<Alignment> &alignments,
    const HeuristicWeights &weights
) {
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


int evaluate_capture_count(
    int captures,
    const HeuristicWeights &weights
) {
    switch (captures) {
        case 2:
            return weights.capture_one;
        case 4:
            return weights.capture_two;
        case 6:
            return weights.capture_three;
        case 8:
            return weights.capture_four;
        default:
            return 0;
    }
}


int compute_captures(
    int possible_captures,
    const HeuristicWeights &weights
) {
    return possible_captures * weights.stone_capture;
}


int compute_player_score(
    const PlayerSituation &player_situation,
    const HeuristicWeights &weights
) {
    int score = 0;

    score += evaluate_alignments(player_situation.alignments, weights);

    score += evaluate_capture_count(player_situation.captured_stones, weights);
    score += compute_captures(player_situation.possible_captures, weights);
    
    score += player_situation.central_position * weights.central_position;

    return score;
}


PlayerSituation player_evaluation(
    CellState player,
    const std::vector<std::vector<int>> &grid,
    const Coordinate cell,
    PlayerSituation &player_situation
) {
    player_situation = check_alignment(grid, cell, player, player_situation);
    // player_situation = check_captures(grid, cell, player, player_situation);
    player_situation = check_central_position(cell, player_situation);

    return player_situation;
}


float evaluation(
    const std::vector<std::vector<int>> &grid,
    const HeuristicWeights &weights,
    const std::array<int, 2> &captures,
    CellState player
){
    CellState opponent = opponent_of(player);

    PlayerSituation current_player_situation{
        .captured_stones = captures[player == BLACK ? 0 : 1]
    };

    PlayerSituation opponent_situation{
        .captured_stones = captures[opponent == BLACK ? 0 : 1]
    };

    for (int row = 0; row < NUMBER_OF_CELLS; ++row) {
        for (int column = 0; column < NUMBER_OF_CELLS; ++column) {

            CellState cell = static_cast<CellState>(grid[row][column]);

            Coordinate coordinate{row, column};

            if (cell == player) {
                current_player_situation = player_evaluation(
                    player,
                    grid,
                    coordinate,
                    current_player_situation
                );
            }
            else if (cell == opponent) {
                opponent_situation = player_evaluation(
                    opponent,
                    grid,
                    coordinate,
                    opponent_situation
                );
            }
        }
    }

    return (
        compute_player_score(current_player_situation, weights)
        - compute_player_score(opponent_situation, weights)
    );
}
