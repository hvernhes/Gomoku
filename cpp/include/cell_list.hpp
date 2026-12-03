#pragma once

# include <array>
# include "board.hpp"


// A list of cells with a fixed capacity (every cell of the board at most
// once): the search builds the moves of each node in one of these, without
// any heap allocation.
struct CellList {
    std::array<Coordinate, BOARD_SIZE>  cells{};
    int                                 count = 0;

    void    push_back(int row, int column) {
        cells[count++] = {row, column};
    }
};
