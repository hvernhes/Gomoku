#pragma once

# include <array>
# include <cstdint>
# include <utility>
# include <vector>
# include "constants.hpp"
# include "structures.hpp"


// Game constants (same values as board_constants.py).
inline constexpr int ALIGN_TO_WIN = 5;
inline constexpr int CAPTURES_TO_WIN = 10;
inline constexpr int BOARD_SIZE = NUMBER_OF_CELLS * NUMBER_OF_CELLS;

// A move captures at most 2 stones in each of the 8 directions.
inline constexpr int MAX_CAPTURED_PER_MOVE = 16;

// The order of the captured stones (and so of the history) follows this
// order: the captures of a move are listed direction by direction.
inline constexpr std::array<std::pair<int, int>, 8> DIRECTIONS {{
    {-1, -1}, {-1, 0}, {-1, 1},
    {0, -1},           {0, 1},
    {1, -1},  {1, 0},  {1, 1}
}};


inline bool in_bounds(int row, int column) {
    return 0 <= row && row < NUMBER_OF_CELLS
        && 0 <= column && column < NUMBER_OF_CELLS;
}


// Stones taken by one move: fixed size, so playing and undoing a move never
// allocates memory.
struct CaptureList {
    std::array<Coordinate, MAX_CAPTURED_PER_MOVE>   cells{};
    int                                             count = 0;
};


// One entry of the history: the played cell and the stones it captured.
struct Move {
    Coordinate  cell;
    CaptureList captured;
};


// Gomoku board: 19x19 grid stored as one flat array (index = row * 19 +
// column), current player, captures and history of the moves.
class Board {
public:
    Board();
    Board(
        const std::array<std::int8_t, BOARD_SIZE>& grid,
        const std::array<int, 3>& captures
    );

    // Reading and writing the grid. No bounds check: the caller tests
    // in_bounds first (the Python bindings check for the user).
    CellState   cell_state(int row, int column) const;
    void        set_cell(int row, int column, CellState state);

    CellState   current_player() const;
    void        set_current_player(CellState player);

    // Number of stones captured BY this player (a pair = 2).
    int         captures(CellState player) const;
    void        set_captures(CellState player, int count);

    const std::vector<Move> &history() const;

    // In the board and empty.
    bool        is_free(int row, int column) const;

    // Stones of `player` that follow each other from (row, column) in one
    // direction, not counting (row, column).
    int         run_length(
                    int row,
                    int column,
                    int d_row,
                    int d_column,
                    CellState player
                ) const;

    // Stones that a stone of `player` placed in (row, column) would capture.
    // Nothing is modified and (row, column) itself is not read.
    CaptureList find_captured(int row, int column, CellState player) const;

    // Does the stone in (row, column) belong to an alignment of 5 or more
    // (on one of the 4 axes)? False for an empty cell.
    bool        has_five_through(int row, int column) const;

    // Can the opponent of `five_player` stop the five through
    // (five_row, five_column) in one move, by a capture that breaks it or
    // that brings it to 10 captures? Assumes it is the opponent's turn.
    // Plays and takes back moves: the board is left as it was.
    bool        can_stop_five(
                    int five_row,
                    int five_column,
                    CellState five_player
                );

    // Winner of the position, seen from the last move: BLACK, WHITE, or
    // EMPTY when nobody won. Not const: it uses can_stop_five.
    CellState   winner();

    // No free cell left (a draw if nobody won).
    bool        is_full() const;

    // Number of axes (out of 4) on which a stone of `player` placed in
    // (row, column) makes a free three. The stone is placed temporarily
    // then removed: (row, column) must be empty.
    int         count_free_threes(int row, int column, CellState player);

    // Free three on one axis, the stone being already placed in
    // (row, column): there is an empty cell e that, filled by `player`,
    // gives an open four containing the stone and e. The four takes 4
    // cells, so e is at most 3 cells from the stone.
    bool        has_free_three(
                    int row,
                    int column,
                    int d_row,
                    int d_column,
                    CellState player
                );

    // Legal for the current player: in the board, free, and not a
    // double-three (unless the move captures a pair).
    bool        is_legal(int row, int column);

    // All the legal moves of the current player, row by row.
    std::vector<Coordinate> legal_moves();

    // Free cells where the current player may not play (double-three).
    std::vector<Coordinate> forbidden_cells();

    // Plays for the current player. Throws std::invalid_argument if the
    // move is not legal.
    void        play(int row, int column);

    // Plays for the current player without testing the double-three rule
    // (the search uses it: a capturing move is always legal). Throws
    // std::invalid_argument if the cell is outside the board or occupied.
    void        play_unchecked(int row, int column);

    // Takes back the last move. Throws std::invalid_argument if there is none.
    void        undo();

private:
    std::array<std::int8_t, BOARD_SIZE> grid_;
    CellState                           current_player_;
    std::array<int, 3>                  captures_;      // indexed by player
    std::vector<Move>                   history_;
};
