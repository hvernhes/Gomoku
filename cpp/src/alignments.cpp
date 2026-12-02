#include <optional>
#include <algorithm>
#include "alignments.hpp"
#include "constants.hpp"
#include "structures.hpp"


std::optional<CellState> get_cell_state(
    const std::vector<std::vector<int>> &grid,
    int row,
    int column
) {
    if (row < 0 || column < 0) {
        return std::nullopt;
    }

    const auto row_index = static_cast<std::size_t>(row);
    const auto column_index = static_cast<std::size_t>(column);

    if (row_index >= grid.size()
        || column_index >= grid[row_index].size()) {
        return std::nullopt;
    }

    return static_cast<CellState>(grid[row_index][column_index]);
}


std::tuple<std::vector<Coordinate>, bool, bool>   get_alignment_properties(
    const std::vector<std::vector<int>> &grid,
    const Coordinate starting_cell,
    const std::pair<int, int> direction,
    CellState player,
    CellState opponent
) {
    std::vector<Coordinate> cells{starting_cell};
    bool                    has_hole = false;
    bool                    second_blocked_end = false;

    for (int i = 1; i < 6; i++) {
        const auto  adjacent_cell = get_cell_state(
            grid,
            starting_cell.row + i * direction.first,
            starting_cell.column + i * direction.second
        );
        
        if (!adjacent_cell || *adjacent_cell == opponent) {
            second_blocked_end = true;
            break;
        }

        else if (*adjacent_cell == player) {
            cells.push_back({
                starting_cell.row + i * direction.first,
                starting_cell.column + i * direction.second
            });
        }
        
        else if (*adjacent_cell == EMPTY) {
            const auto  second_adjacent_cell = get_cell_state(
                grid,
                starting_cell.row + (i + 1) * direction.first,
                starting_cell.column + (i + 1) * direction.second
            );

            if (second_adjacent_cell && *second_adjacent_cell == EMPTY) {
                break;
            }
            else if (!has_hole) {
                has_hole = true;
            }
            else {
                break;
            }
        }
    }

    return {cells, has_hole, second_blocked_end};
}


std::tuple<int, bool>   start_of_alignment(
    const std::vector<std::vector<int>> &grid,
    const Coordinate starting_cell,
    const std::pair<int, int> direction,
    CellState player
) {
    const auto  next_cell = get_cell_state(
        grid,
        starting_cell.row + direction.first * 2,
        starting_cell.column + direction.second * 2
    );

    if (next_cell && *next_cell == EMPTY) {
        return {-1, false};
    }
    else if (!next_cell || *next_cell != player) {
        return {-1, true};
    }

    const auto  opposite_cell = get_cell_state(
        grid,
        starting_cell.row - direction.first,
        starting_cell.column - direction.second
    );

    if (opposite_cell && *opposite_cell == EMPTY) {
        return {1, false};
    }
    else if (!opposite_cell || *opposite_cell != player) {
        return {1, true};
    }

    return {0, true};
}


bool same_alignment(
    const Alignment& first,
    const Alignment& second
) {
    if (first.cells.size() != second.cells.size()) {
        return false;
    }

    for (const Coordinate& cell : first.cells) {
        if (std::find(
            second.cells.begin(),
            second.cells.end(),
            cell
        ) == second.cells.end()) {
            return false;
        }
    }

    return true;
}


std::vector<Alignment>  add_alignment(
    std::vector<Alignment> &alignments,
    const std::vector<std::vector<int>> &grid,
    const Coordinate starting_cell,
    const std::pair<int, int> direction,
    CellState player,
    CellState opponent,
    bool first_end_blocked
) {
    auto [cells, has_hole, second_end_blocked] = get_alignment_properties(
        grid,
        starting_cell,
        direction,
        player,
        opponent
    );

    if (cells.size() >= 3) {
        Alignment new_alignment = {cells, has_hole, 2 - static_cast<int>(first_end_blocked) - static_cast<int>(second_end_blocked)};

        bool already_exists = false;
        for (const Alignment& alignment : alignments) {
            if (same_alignment(alignment, new_alignment)) {
                already_exists = true;
                break;
            }
        }
        if (!already_exists) {
            alignments.push_back(new_alignment);
        }
    }

    return alignments;
}


std::vector<Alignment>  handle_blocked_adjacent_cell(
    std::vector<Alignment> &alignments,
    const std::vector<std::vector<int>> &grid,
    const Coordinate starting_cell,
    const std::pair<int, int> direction,
    CellState player,
    CellState opponent
) {
    const std::pair<int, int>   opposite_direction = {
        -direction.first,
        -direction.second
    };
    alignments = add_alignment(
        alignments,
        grid,
        starting_cell,
        opposite_direction,
        player,
        opponent,
        true
    );

    return alignments;
}


std::vector<Alignment>  handle_empty_adjacent_cell(
    std::vector<Alignment> &alignments,
    const std::vector<std::vector<int>> &grid,
    const Coordinate starting_cell,
    const std::pair<int, int> direction,
    CellState player,
    CellState opponent
) {
    auto [sign, blocked] = start_of_alignment(
        grid,
        starting_cell,
        direction,
        player
    );

    if (sign != 0) {
        const std::pair<int, int>   good_direction = {
            sign * direction.first,
            sign * direction.second,
        };
        alignments = add_alignment(
            alignments,
            grid,
            starting_cell,
            good_direction,
            player,
            opponent,
            blocked
        );
    }

    return alignments;
}


std::vector<Alignment>  handle_same_player_adjacent_cell(
    std::vector<Alignment> &alignments,
    const std::vector<std::vector<int>> &grid,
    const Coordinate starting_cell,
    const std::pair<int, int> direction,
    CellState player,
    CellState opponent
) {
    std::pair<int, int>   opposite_direction = {
        -direction.first,
        -direction.second
    };
    const auto  opposite_cell = get_cell_state(
        grid,
        starting_cell.row + opposite_direction.first,
        starting_cell.column + opposite_direction.second
    );

    if (!opposite_cell || *opposite_cell == opponent) {
        alignments = add_alignment(
            alignments,
            grid,
            starting_cell,
            direction,
            player,
            opponent,
            true
        );
    }

    else if (*opposite_cell == EMPTY) {
        const auto  second_opposite_cell = get_cell_state(
            grid,
            starting_cell.row + opposite_direction.first * 2,
            starting_cell.column + opposite_direction.second * 2
        );
        if (!second_opposite_cell || *second_opposite_cell != player) {
            alignments = add_alignment(
                alignments,
                grid,
                starting_cell,
                direction,
                player,
                opponent,
                false
            );
        }
    }

    return alignments;
}


std::vector<Alignment>  get_alignment(
    const std::vector<std::vector<int>> &grid,
    const Coordinate starting_cell,
    CellState player
) {
    std::vector<Alignment>  alignments;
    CellState               opponent = opponent_of(player);

    for (const auto direction : AXES) {
        const auto  adjacent_cell = get_cell_state(
            grid,
            starting_cell.row + direction.first,
            starting_cell.column + direction.second
        );

        if (!adjacent_cell || *adjacent_cell == opponent) {
            handle_blocked_adjacent_cell(
                alignments,
                grid,
                starting_cell,
                direction,
                player,
                opponent
            );
        }

        else if (*adjacent_cell == EMPTY) {
            handle_empty_adjacent_cell(
                alignments,
                grid,
                starting_cell,
                direction,
                player,
                opponent
            );
        }

        else if (*adjacent_cell == player) {
            handle_same_player_adjacent_cell(
                alignments,
                grid,
                starting_cell,
                direction,
                player,
                opponent
            );
        }
    }

    return alignments;
}


PlayerSituation check_alignment(
    const std::vector<std::vector<int>> &grid,
    const Coordinate cell,
    CellState player,
    PlayerSituation &player_situation
) {
    std::vector<Alignment> alignments = get_alignment(
        grid,
        cell,
        player
    );

    for (const Alignment &alignment : alignments) {
        bool already_exists = false;
        for (const Alignment &existing_alignment : player_situation.alignments) {
            if (same_alignment(alignment, existing_alignment)) {
                already_exists = true;
                break;
            }
        }
        if (!already_exists) {
            player_situation.alignments.push_back(alignment);
        }
    }

    return player_situation;
}
