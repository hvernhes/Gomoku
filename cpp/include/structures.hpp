#pragma once

# include <vector>


struct  Coordinate {
    int row;
    int column;

    bool operator==(const Coordinate& other) const {
        return row == other.row && column == other.column;
    }
};


struct  Alignment {
    std::vector<Coordinate> cells;
    bool                    broken;
    int                     free;
};


struct  PlayerSituation {
    std::vector<Alignment>  alignments;
    int                     captured_stones;
    int                     possible_captures;
    int                     central_position;
};
