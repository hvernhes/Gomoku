#pragma once

# include "board.hpp"
# include "cell_list.hpp"


// Largest square distance between a candidate cell and a stone. 1 gives about
// 4 times fewer positions than 2 for the same move on the positions measured;
// 2 also sees the moves "with a hole" (X X . X).
inline constexpr int CANDIDATE_RADIUS = 1;

inline constexpr int CENTER = NUMBER_OF_CELLS / 2;


// Free cells at square distance <= radius from a stone (of either colour),
// row by row. A board without any stone: the centre only. Nothing is
// modified.
CellList    candidate_cells(const Board &board, int radius = CANDIDATE_RADIUS);
