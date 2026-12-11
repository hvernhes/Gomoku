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


// Free cells where `player` would capture at least one pair if he played
// there, row by row. A capture needs an opponent stone right next to the
// played cell, so the candidate cells at distance 1 are enough (the radius is
// fixed here, it does not follow the setting of the search). No legality
// test: a move that captures is always legal (see Board::is_legal). Nothing
// is modified.
CellList    capture_cells(const Board &board, CellState player);
