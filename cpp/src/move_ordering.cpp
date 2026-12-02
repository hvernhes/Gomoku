#include <array>
#include "move_ordering.hpp"


int center_bonus(int row, int column) {
    const int   last = NUMBER_OF_CELLS - 1;
    int         bonus = 0;

    for (const int margin : {CENTRAL_FAR, CENTRAL_MEDIUM, CENTRAL}) {
        if (margin <= row && row <= last - margin
            && margin <= column && column <= last - margin) {
            bonus++;
        }
    }

    return bonus;
}


int line_score(int length, int open_ends, const HeuristicWeights &weights) {
    if (length >= 5) {
        return weights.five_open_stones;
    }
    if (length == 4) {
        if (open_ends == 2) {
            return weights.four_open_stones;
        }
        if (open_ends == 1) {
            return weights.four_half_blocked_stones;
        }
        return weights.four_blocked_stones;
    }
    if (length == 3) {
        if (open_ends == 2) {
            return weights.three_open_stones;
        }
        if (open_ends == 1) {
            return weights.three_half_blocked_stones;
        }
        return weights.three_blocked_stones;
    }

    return 0;
}


int stone_value(
    const Board &board,
    int row,
    int column,
    CellState player,
    const HeuristicWeights &weights
) {
    int value = 0;

    for (const auto &[d_row, d_column] : AXES) {
        const int   back = board.run_length(row, column, -d_row, -d_column, player);
        const int   ahead = board.run_length(row, column, d_row, d_column, player);
        const int   open_ends =
            board.is_free(row - (back + 1) * d_row, column - (back + 1) * d_column)
            + board.is_free(row + (ahead + 1) * d_row, column + (ahead + 1) * d_column);

        value += line_score(1 + back + ahead, open_ends, weights);
    }

    const int   pairs = board.find_captured(row, column, player).count / 2;

    return value + pairs * weights.stone_capture;
}


bool    has_neighbor(const Board &board, int row, int column) {
    for (const auto &[d_row, d_column] : DIRECTIONS) {
        const int   neighbor_row = row + d_row;
        const int   neighbor_column = column + d_column;

        if (in_bounds(neighbor_row, neighbor_column)
            && board.cell_state(neighbor_row, neighbor_column) != EMPTY) {
            return true;
        }
    }

    return false;
}


int score_move(
    const Board &board,
    int row,
    int column,
    const HeuristicWeights &weights
) {
    const int   center = center_bonus(row, column);

    if (!has_neighbor(board, row, column)) {
        // No occupied neighbour: stone_value would be exactly 0 for both
        // players, only the centre bonus is left.
        return center;
    }

    const CellState player = board.current_player();

    return stone_value(board, row, column, player, weights)
        + stone_value(board, row, column, opponent_of(player), weights)
        + center;
}


void    order_moves(
    const Board &board,
    CellList &moves,
    const HeuristicWeights &weights
) {
    struct Scored {
        int         score;
        Coordinate  cell;
    };
    std::array<Scored, BOARD_SIZE>  scored;

    for (int i = 0; i < moves.count; ++i) {
        const Coordinate    cell = moves.cells[i];

        scored[i] = {score_move(board, cell.row, cell.column, weights), cell};
    }

    // Stable insertion sort, best score first. std::stable_sort may allocate
    // a buffer; this one never does, and a node has a few dozen moves.
    for (int i = 1; i < moves.count; ++i) {
        const Scored    current = scored[i];
        int             j = i - 1;

        while (j >= 0 && scored[j].score < current.score) {
            scored[j + 1] = scored[j];
            --j;
        }
        scored[j + 1] = current;
    }

    for (int i = 0; i < moves.count; ++i) {
        moves.cells[i] = scored[i].cell;
    }
}
