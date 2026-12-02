#pragma once

# include "board.hpp"
# include "cell_list.hpp"
# include "weights.hpp"


// Move ordering: try the promising moves first so that alpha-beta cuts
// earlier. It never changes the result of the search, only the number of
// positions. The weights are the ones of the heuristic; the lines through a
// cell are computed here.

// Bonus of the central zones containing the cell (+1 per zone).
int     center_bonus(int row, int column);

// Score of a continuous line of `length` stones with `open_ends` free ends
// (0, 1 or 2), on the scale of the heuristic.
int     line_score(int length, int open_ends, const HeuristicWeights &weights);

// What a stone of `player` placed in (row, column) would bring: the
// continuous lines it makes on the 4 axes plus the immediate captures.
// Nothing is played or modified.
int     stone_value(
            const Board &board,
            int row,
            int column,
            CellState player,
            const HeuristicWeights &weights
        );

// True if one of the 8 neighbours is occupied. Otherwise no line of 3 and no
// capture is possible around the cell, and stone_value is exactly 0.
bool    has_neighbor(const Board &board, int row, int column);

// Quick score of a move for the current player: what it brings him, plus what
// it takes from the opponent (who would gain as much there).
int     score_move(
            const Board &board,
            int row,
            int column,
            const HeuristicWeights &weights
        );

// Sorts the moves from the most to the least promising. The sort is stable:
// for equal scores the original order is kept.
void    order_moves(
            const Board &board,
            CellList &moves,
            const HeuristicWeights &weights
        );
