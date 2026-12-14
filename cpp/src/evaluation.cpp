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
        if (alignment.stones_count >= 5 && alignment.broken == false) {
            score += weights.five_open_stones;
        }

        else if (alignment.stones_count >= 4 && alignment.has_five_potential) {
            if (alignment.free == 2 && alignment.broken == false) {
                score += weights.four_open_stones;
            }
            else if (alignment.free == 1 || alignment.broken == true || alignment.stones_count >= 5) {
                score += weights.four_half_blocked_stones;
            }
            else {
                score += weights.four_blocked_stones;
            }
        }

        else if (alignment.stones_count == 3 && alignment.has_five_potential) {
            if (alignment.free == 2) {
                score += weights.three_open_stones;
            }
            else if (alignment.free == 1) {
                score += weights.three_half_blocked_stones;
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


float get_capture_threat_rate(
    const std::array<Coordinate, 2> &threat,
    const std::vector<Alignment> &opponent_alignments
) {
    float rate = 1.0f;

    for (const Alignment &alignment : opponent_alignments) {
        bool threatens_alignment = false;

        for (const Coordinate &threatened_cell : threat) {
            for (std::size_t i = 0; i < alignment.stones_count; ++i) {
                if (
                    alignment.cells[i].row == threatened_cell.row
                    && alignment.cells[i].column == threatened_cell.column
                ) {
                    threatens_alignment = true;
                    break;
                }
            }

            if (threatens_alignment)
                break;
        }

        if (threatens_alignment) {
            switch (alignment.stones_count) {
                case 3:
                    rate = std::max(rate, 1.5f);
                    break;
                case 4:
                    rate = std::max(rate, 2.0f);
                    break;
                default:
                    if (alignment.stones_count >= 5)
                        rate = std::max(rate, 3.0f);
                    break;
            }
        }
    }

    return rate;
}


int compute_captures(
    const HeuristicWeights &weights,
    const std::vector<std::array<Coordinate, 2>> &threaten_cells,
    const std::vector<Alignment> &opponent_alignments
) {
    int capture_score = 0;

    for (const auto &threat : threaten_cells) {
        float rate = get_capture_threat_rate(
            threat,
            opponent_alignments
        );

        capture_score += weights.stone_capture * rate;
    }

    return static_cast<int>(capture_score);
}


// int compute_captures(
//     int possible_captures,
//     const HeuristicWeights &weights,
// ) {
//     return possible_captures * weights.stone_capture;
// }


int compute_player_score(
    const PlayerSituation &player_situation,
    const HeuristicWeights &weights,
    const std::vector<Alignment> &opponent_alignments
) {
    int score = 0;

    score += evaluate_alignments(player_situation.alignments, weights);

    score += evaluate_capture_count(player_situation.captured_stones, weights);
    score += compute_captures(weights, player_situation.threaten_cells, opponent_alignments);
    
    score += player_situation.central_position * weights.central_position;

    return score;
}


void    player_evaluation(
    CellState player,
    const std::vector<std::vector<int>> &grid,
    const Coordinate cell,
    PlayerSituation &player_situation
) {
    check_alignment(grid, cell, player, player_situation);
    check_central_position(cell, player_situation);
}


float evaluation(
    const std::vector<std::vector<int>> &grid,
    const HeuristicWeights &player_weights,
    const HeuristicWeights &opponent_weights,
    const std::array<int, 2> &captures,
    CellState player
){
    CellState opponent = opponent_of(player);

    PlayerSituation current_player_situation{
        .captured_stones = static_cast<std::size_t>(captures[player == BLACK ? 0 : 1])
    };

    PlayerSituation opponent_situation{
        .captured_stones = static_cast<std::size_t>(captures[opponent == BLACK ? 0 : 1])
    };

    for (int row = 0; row < NUMBER_OF_CELLS; ++row) {
        for (int column = 0; column < NUMBER_OF_CELLS; ++column) {

            CellState cell = static_cast<CellState>(grid[row][column]);

            Coordinate coordinate{row, column};

            if (cell == player) {
                player_evaluation(
                    player,
                    grid,
                    coordinate,
                    current_player_situation
                );
            }
            else if (cell == opponent) {
                player_evaluation(
                    opponent,
                    grid,
                    coordinate,
                    opponent_situation
                );
            }
        }
    }

    return (
        compute_player_score(current_player_situation, player_weights, opponent_situation.alignments)
        - compute_player_score(opponent_situation, opponent_weights, current_player_situation.alignments)
    );
}
