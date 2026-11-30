#include <optional>
#include <algorithm>
#include "alignments.hpp"
#include "constants.hpp"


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
    auto properties = get_alignment_properties(
        grid,
        starting_cell,
        direction,
        player,
        opponent
    );
    std::vector<Coordinate> cells = std::get<0>(properties);
    bool has_hole = std::get<1>(properties);
    bool second_end_blocked = std::get<2>(properties);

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
