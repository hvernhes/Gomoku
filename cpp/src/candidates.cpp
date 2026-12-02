#include <algorithm>
#include <array>
#include "candidates.hpp"


CellList    candidate_cells(const Board &board, int radius) {
    std::array<bool, BOARD_SIZE>    marked{};
    bool                            has_stone = false;
    const int                       last = NUMBER_OF_CELLS - 1;

    for (int row = 0; row < NUMBER_OF_CELLS; ++row) {
        for (int column = 0; column < NUMBER_OF_CELLS; ++column) {
            if (board.cell_state(row, column) == EMPTY) {
                continue;
            }
            has_stone = true;

            // The square around the stone, cut at the edges of the board.
            const int   row_end = std::min(last, row + radius);
            const int   column_end = std::min(last, column + radius);

            for (int r = std::max(0, row - radius); r <= row_end; ++r) {
                for (int c = std::max(0, column - radius); c <= column_end; ++c) {
                    if (board.cell_state(r, c) == EMPTY) {
                        marked[r * NUMBER_OF_CELLS + c] = true;
                    }
                }
            }
        }
    }

    CellList    candidates;

    if (!has_stone) {
        candidates.push_back(CENTER, CENTER);
        return candidates;
    }

    // Scanning the marks gives the cells row by row, like the Python version.
    for (int index = 0; index < BOARD_SIZE; ++index) {
        if (marked[index]) {
            candidates.push_back(index / NUMBER_OF_CELLS, index % NUMBER_OF_CELLS);
        }
    }

    return candidates;
}
