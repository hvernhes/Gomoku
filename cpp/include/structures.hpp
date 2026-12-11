#pragma once

# include <vector>
# include <array>
# include <algorithm>
# include <cstddef>
# include <stdexcept>

struct  Coordinate {
    int row;
    int column;

    bool operator==(const Coordinate& other) const {
        return row == other.row && column == other.column;
    }
};


struct  Alignment {
    std::array<Coordinate, 6>   cells;
    std::size_t                 stones_count;
    bool                        broken;
    int                         free;
    bool                        has_five_potential;

    Alignment(
        const std::array<Coordinate, 6>& cells,
        std::size_t stones_count,
        bool broken,
        int free,
        bool has_five_potential
    ) : cells(cells),
        stones_count(stones_count),
        broken(broken),
        free(free),
        has_five_potential(has_five_potential) {}

    Alignment(
        const std::vector<Coordinate>& cells,
        std::size_t stones_count,
        bool broken,
        int free,
        bool has_five_potential
    ) : stones_count(stones_count), broken(broken), free(free), has_five_potential(has_five_potential) {
        if (cells.size() != stones_count || stones_count > this->cells.size()) {
            throw std::invalid_argument("Invalid alignment cells");
        }

        std::copy(cells.begin(), cells.end(), this->cells.begin());
    }
};


struct  PlayerSituation {
    std::vector<Alignment>                  alignments{};
    std::size_t                             captured_stones{};
    int                                     possible_captures{};
    std::vector<std::array<Coordinate, 2>>  threaten_cells{};
    int                                     central_position{};
};
