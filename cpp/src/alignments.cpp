#include <optional>
#include <algorithm>
#include "alignments.hpp"
#include "constants.hpp"
#include "structures.hpp"
#include <iostream>

void    get_capture_possibilities(
    const std::vector<std::vector<int>> &grid,
    const Coordinate first_adjacent_cell,
    const std::pair<int, int> direction,
    CellState opponent,
    PlayerSituation &player_situation
) {
    bool    valid_direction = true;

    for (int i = 1; i < 3; i++) {
        const auto  next_cell = get_cell_state(
            grid,
            first_adjacent_cell.row + i * direction.first,
            first_adjacent_cell.column + i * direction.second
        );

        if (!next_cell) {
            valid_direction = false;
            break;
        }

        if (i == 1) {
            if (*next_cell != opponent) {
                valid_direction = false;
                break;
            }
        }

        else {
            if (*next_cell != EMPTY) {
                valid_direction = false;
                break;
            }
        }
    }
    if (valid_direction) {
        player_situation.possible_captures++;
    }
}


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


std::size_t check_empty_space_in_other_direction(
    const std::vector<std::vector<int>> &grid,
    const Coordinate starting_cell,
    const std::pair<int, int> direction
) {
    std::size_t empty_space = 0;

    const auto  opposite_cell = get_cell_state(
        grid,
        starting_cell.row + direction.first,
        starting_cell.column + direction.second
    );
    if (opposite_cell && *opposite_cell == EMPTY) {
        empty_space++;
        const auto  second_opposite_cell = get_cell_state(
            grid,
            starting_cell.row + 2 * direction.first,
            starting_cell.column + 2 * direction.second
        );
        if (second_opposite_cell && *second_opposite_cell == EMPTY) {
            empty_space++;
        }
    }

    return empty_space;
}


std::tuple<std::array<Coordinate, 6>, std::size_t, bool, bool, std::size_t>  get_alignment_properties(
    const std::vector<std::vector<int>> &grid,
    const Coordinate starting_cell,
    const std::pair<int, int> direction,
    CellState player,
    CellState opponent,
    PlayerSituation &player_situation
) {
    std::array<Coordinate, 6>   cells;
    bool                        has_hole = false;
    bool                        second_blocked_end = false;
    std::size_t                 stones_count = 1;
    std::size_t                 empty_space = 0;

    cells[0] = starting_cell;
    for (int i = 1; i < 6; i++) {
        const Coordinate    adjacent_cell = {
            starting_cell.row + i * direction.first,
            starting_cell.column + i * direction.second
        };
        const auto  adjacent_cell_state = get_cell_state(
            grid,
            adjacent_cell.row,
            adjacent_cell.column
        );
        
        std::cout << "Adjacent cell state:" << *adjacent_cell_state << std::endl;
        if (!adjacent_cell_state) {
            second_blocked_end = true;
            break;
        }

        else if (*adjacent_cell_state == opponent) {
            get_capture_possibilities(
                grid,
                adjacent_cell,
                direction,
                opponent,
                player_situation
            );
            second_blocked_end = true;
            break;
        }

        else if (*adjacent_cell_state == player) {
            cells[stones_count] = {
                starting_cell.row + i * direction.first,
                starting_cell.column + i * direction.second
            };
            stones_count++;
        }
        
        else if (*adjacent_cell_state == EMPTY) {
            empty_space++;
            const auto  second_adjacent_cell = get_cell_state(
                grid,
                starting_cell.row + (i + 1) * direction.first,
                starting_cell.column + (i + 1) * direction.second
            );

            if (second_adjacent_cell && *second_adjacent_cell == EMPTY) {
                empty_space++;
                break;
            }
            else {
                empty_space += check_empty_space_in_other_direction(
                    grid, starting_cell, {-direction.first, -direction.second}
                );
                if (!has_hole) {
                    has_hole = true;
                }
                else {
                    break;
                }
            }
        }
    }
    std::cout << "Empty:" << empty_space << std::endl;

    return {cells, stones_count, has_hole, second_blocked_end, empty_space};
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
    if (first.stones_count != second.stones_count) {
        return false;
    }

    return std::is_permutation(
        first.cells.begin(),
        first.cells.begin() + first.stones_count,
        second.cells.begin(),
        second.cells.begin() + second.stones_count
    );
}


bool    get_five_potential(
    std::size_t stones_count,
    bool has_hole,
    int free,
    std::size_t empty_space
) {
    std::cout << "Stones count:" << stones_count <<std::endl;
    std::cout << "Free:" << free <<std::endl;
    std::cout << "Has Hole:" << has_hole <<std::endl;
    std::cout << "Empty space:" << empty_space <<std::endl;

    if (stones_count >= 5) {
        return true;
    }
    else if (stones_count == 4) {
        if (has_hole || free >= 1) {
            return true;
        }
    }
    else if (stones_count == 3) {
        if (free == 2
            || (free == 1 && (has_hole || empty_space >= 2))
        ) {
            return true;
        }
    }

    return false;
}


void    add_alignment(
    std::vector<Alignment> &alignments,
    const std::vector<std::vector<int>> &grid,
    const Coordinate starting_cell,
    const std::pair<int, int> direction,
    CellState player,
    CellState opponent,
    bool first_end_blocked,
    PlayerSituation &player_situation
) {
    bool    has_five_potential;
    int     free;

    auto [cells, stones_count, has_hole, second_end_blocked, empty_space] = get_alignment_properties(
        grid,
        starting_cell,
        direction,
        player,
        opponent,
        player_situation
    );

    if (stones_count >= 3) {
        free = 2 - static_cast<int>(first_end_blocked) - static_cast<int>(second_end_blocked);
        has_five_potential = get_five_potential(stones_count, has_hole, free, empty_space);
        Alignment new_alignment = {
            cells,
            stones_count,
            has_hole,
            free,
            has_five_potential
        };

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
}


void    handle_blocked_adjacent_cell(
    std::vector<Alignment> &alignments,
    const std::vector<std::vector<int>> &grid,
    const Coordinate starting_cell,
    const std::pair<int, int> direction,
    CellState player,
    CellState opponent,
    std::optional<Coordinate> adjacent_cell,
    PlayerSituation &player_situation
) {

    if (adjacent_cell) {
        const auto  adjacent_cell_state = get_cell_state(
            grid,
            adjacent_cell->row,
            adjacent_cell->column
        );
        if (adjacent_cell_state && *adjacent_cell_state == opponent) {
            get_capture_possibilities(
                grid,
                *adjacent_cell,
                direction,
                opponent,
                player_situation
            );
        }
    }

    const std::pair<int, int>   opposite_direction = {
        -direction.first,
        -direction.second
    };
    add_alignment(
        alignments,
        grid,
        starting_cell,
        opposite_direction,
        player,
        opponent,
        true,
        player_situation
    );
}


void    handle_empty_adjacent_cell(
    std::vector<Alignment> &alignments,
    const std::vector<std::vector<int>> &grid,
    const Coordinate starting_cell,
    const std::pair<int, int> direction,
    CellState player,
    CellState opponent,
    PlayerSituation &player_situation
) {
    auto [sign, blocked] = start_of_alignment(
        grid,
        starting_cell,
        direction,
        player
    );

    std::cout << "Start of alignment, sign:" << sign << std::endl;
    if (sign != 0) {
        const std::pair<int, int>   good_direction = {
            sign * direction.first,
            sign * direction.second,
        };
        add_alignment(
            alignments,
            grid,
            starting_cell,
            good_direction,
            player,
            opponent,
            blocked,
            player_situation
        );
    }
}


void    handle_same_player_adjacent_cell(
    std::vector<Alignment> &alignments,
    const std::vector<std::vector<int>> &grid,
    const Coordinate starting_cell,
    const std::pair<int, int> direction,
    CellState player,
    CellState opponent,
    PlayerSituation &player_situation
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
        add_alignment(
            alignments,
            grid,
            starting_cell,
            direction,
            player,
            opponent,
            true,
            player_situation
        );
    }

    else if (*opposite_cell == EMPTY) {
        const auto  second_opposite_cell = get_cell_state(
            grid,
            starting_cell.row + opposite_direction.first * 2,
            starting_cell.column + opposite_direction.second * 2
        );
        if (!second_opposite_cell || *second_opposite_cell != player) {
            add_alignment(
                alignments,
                grid,
                starting_cell,
                direction,
                player,
                opponent,
                false,
                player_situation
            );
        }
    }
}


std::vector<Alignment>  get_alignment(
    const std::vector<std::vector<int>> &grid,
    const Coordinate starting_cell,
    CellState player,
    PlayerSituation &player_situation
) {
    std::vector<Alignment>  alignments;
    CellState               opponent = opponent_of(player);

    std::cout << "In get alignment" << std::endl;
    for (const auto direction : AXES) {
        const Coordinate    adjacent_cell = {
            starting_cell.row + direction.first,
            starting_cell.column + direction.second
        };
        const auto  adjacent_cell_state = get_cell_state(
            grid,
            adjacent_cell.row,
            adjacent_cell.column
        );

        if (!adjacent_cell_state || *adjacent_cell_state == opponent) {
            std::cout << "blocked" <<std::endl;
            handle_blocked_adjacent_cell(
                alignments,
                grid,
                starting_cell,
                direction,
                player,
                opponent,
                adjacent_cell,
                player_situation
            );
        }

        else if (*adjacent_cell_state == EMPTY) {
            std::cout << "handle empty adjacent cell" << std::endl;
            handle_empty_adjacent_cell(
                alignments,
                grid,
                starting_cell,
                direction,
                player,
                opponent,
                player_situation
            );
        }

        else if (*adjacent_cell_state == player) {
            std::cout << "same player" <<std::endl;
            handle_same_player_adjacent_cell(
                alignments,
                grid,
                starting_cell,
                direction,
                player,
                opponent,
                player_situation
            );
        }
    }

    return alignments;
}


void    check_alignment(
    const std::vector<std::vector<int>> &grid,
    const Coordinate cell,
    CellState player,
    PlayerSituation &player_situation
) {
    std::vector<Alignment> alignments = get_alignment(
        grid,
        cell,
        player,
        player_situation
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
}
