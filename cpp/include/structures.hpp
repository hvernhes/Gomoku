#pragma once

# include <vector>
# include <array>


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
};


struct  PlayerSituation {
    std::vector<Alignment>  alignments;
    std::size_t             captured_stones;
    int                     possible_captures;
    int                     central_position;
};
