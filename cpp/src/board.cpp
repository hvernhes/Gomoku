#include <stdexcept>
#include <string>
#include "board.hpp"


namespace {

std::invalid_argument   illegal_move_error(int row, int column) {
    return std::invalid_argument(
        "illegal move: (" + std::to_string(row) + ", "
        + std::to_string(column) + ")"
    );
}

}  // namespace


Board::Board()
    : grid_{},
      current_player_(BLACK),
      captures_{0, 0, 0}
{
    // A search plays only a few moves in a row: no reallocation afterwards.
    history_.reserve(512);
}


Board::Board(
    const std::array<std::int8_t, BOARD_SIZE>& grid,
    const std::array<int, 3>& captures
)
    : grid_(grid),
      current_player_(BLACK),
      captures_(captures)
{
    // A search plays only a few moves in a row: no reallocation afterwards.
    history_.reserve(512);
}


CellState   Board::cell_state(int row, int column) const {
    return static_cast<CellState>(grid_[row * NUMBER_OF_CELLS + column]);
}


void    Board::set_cell(int row, int column, CellState state) {
    grid_[row * NUMBER_OF_CELLS + column] = static_cast<std::int8_t>(state);
}


CellState   Board::current_player() const {
    return current_player_;
}


void    Board::set_current_player(CellState player) {
    current_player_ = player;
}


int Board::captures(CellState player) const {
    return captures_[player];
}


void    Board::set_captures(CellState player, int count) {
    captures_[player] = count;
}


const std::vector<Move> &Board::history() const {
    return history_;
}


bool    Board::is_free(int row, int column) const {
    return in_bounds(row, column) && cell_state(row, column) == EMPTY;
}


int Board::run_length(
    int row,
    int column,
    int d_row,
    int d_column,
    CellState player
) const {
    int count = 0;

    row += d_row;
    column += d_column;
    while (in_bounds(row, column) && cell_state(row, column) == player) {
        count++;
        row += d_row;
        column += d_column;
    }

    return count;
}


CaptureList Board::find_captured(
    int row,
    int column,
    CellState player
) const {
    const CellState opponent = opponent_of(player);
    CaptureList     captured;

    for (const auto &[d_row, d_column] : DIRECTIONS) {
        const int   end_row = row + 3 * d_row;
        const int   end_column = column + 3 * d_column;

        // Straight line: if the 3rd cell is in the board, so are the first
        // two. One bounds test per direction.
        if (!in_bounds(end_row, end_column)) {
            continue;
        }

        const int   first_row = row + d_row;
        const int   first_column = column + d_column;
        const int   second_row = row + 2 * d_row;
        const int   second_column = column + 2 * d_column;

        if (cell_state(first_row, first_column) == opponent
            && cell_state(second_row, second_column) == opponent
            && cell_state(end_row, end_column) == player) {
            captured.cells[captured.count++] = {first_row, first_column};
            captured.cells[captured.count++] = {second_row, second_column};
        }
    }

    return captured;
}


void    Board::play_unchecked(int row, int column) {
    if (!is_free(row, column)) {
        throw illegal_move_error(row, column);
    }

    const CellState player = current_player_;
    Move            move;

    set_cell(row, column, player);
    move.cell = {row, column};
    move.captured = find_captured(row, column, player);
    for (int i = 0; i < move.captured.count; ++i) {
        set_cell(move.captured.cells[i].row, move.captured.cells[i].column, EMPTY);
    }
    captures_[player] += move.captured.count;
    history_.push_back(move);

    current_player_ = opponent_of(player);
}


void    Board::undo() {
    if (history_.empty()) {
        throw std::invalid_argument("nothing to undo");
    }

    const Move move = history_.back();
    history_.pop_back();

    // We become again the player who played this move.
    const CellState player = opponent_of(current_player_);
    current_player_ = player;

    set_cell(move.cell.row, move.cell.column, EMPTY);
    // The removed stones belonged to the opponent of this player.
    const CellState victim = opponent_of(player);
    for (int i = 0; i < move.captured.count; ++i) {
        set_cell(move.captured.cells[i].row, move.captured.cells[i].column, victim);
    }
    captures_[player] -= move.captured.count;
}


bool    Board::has_five_through(int row, int column) const {
    const CellState player = cell_state(row, column);

    if (player == EMPTY) {
        return false;
    }
    for (const auto &[d_row, d_column] : AXES) {
        const int   length = 1
            + run_length(row, column, d_row, d_column, player)
            + run_length(row, column, -d_row, -d_column, player);

        if (length >= ALIGN_TO_WIN) {
            return true;
        }
    }

    return false;
}


bool    Board::can_stop_five(
    int five_row,
    int five_column,
    CellState five_player
) {
    // Only a capture can stop a five, and a capturing move is always legal
    // (see is_legal), so is_legal is not called: the double-three test is
    // expensive and this function is called often during the search.
    // A capture needs a stone of `five_player` next to the played cell: only
    // the free neighbours of its stones are looked at.
    const CellState             stopper = opponent_of(five_player);
    std::array<bool, BOARD_SIZE>    checked{};

    for (int row = 0; row < NUMBER_OF_CELLS; ++row) {
        for (int column = 0; column < NUMBER_OF_CELLS; ++column) {
            if (cell_state(row, column) != five_player) {
                continue;
            }
            for (const auto &[d_row, d_column] : DIRECTIONS) {
                const int   next_row = row + d_row;
                const int   next_column = column + d_column;

                if (!in_bounds(next_row, next_column)) {
                    continue;
                }
                const int   index = next_row * NUMBER_OF_CELLS + next_column;
                if (checked[index]) {
                    continue;
                }
                checked[index] = true;
                if (!is_free(next_row, next_column)) {
                    continue;
                }
                if (find_captured(next_row, next_column, stopper).count == 0) {
                    continue;
                }

                play_unchecked(next_row, next_column);
                const bool  stops = captures(stopper) >= CAPTURES_TO_WIN
                    || !has_five_through(five_row, five_column);
                undo();
                if (stops) {
                    return true;
                }
            }
        }
    }

    return false;
}


CellState   Board::winner() {
    if (history_.empty()) {
        return EMPTY;
    }

    const Coordinate    last = history_.back().cell;
    const CellState     mover = cell_state(last.row, last.column);
    const CellState     other = opponent_of(mover);

    // 1. 10 captured stones: the win by capture comes first.
    if (captures(mover) >= CAPTURES_TO_WIN) {
        return mover;
    }

    // 2. The five made by the opponent on the previous move is still there:
    // the player could not break it (endgame capture).
    if (history_.size() >= 2) {
        const Coordinate    previous = history_[history_.size() - 2].cell;

        if (cell_state(previous.row, previous.column) == other
            && has_five_through(previous.row, previous.column)) {
            return other;
        }
    }

    // 3. The last move makes a five that the opponent cannot stop.
    if (has_five_through(last.row, last.column)
        && !can_stop_five(last.row, last.column, mover)) {
        return mover;
    }

    return EMPTY;
}


bool    Board::is_full() const {
    for (const std::int8_t cell : grid_) {
        if (cell == EMPTY) {
            return false;
        }
    }

    return true;
}


bool    Board::has_free_three(
    int row,
    int column,
    int d_row,
    int d_column,
    CellState player
) {
    for (int step = -3; step <= 3; ++step) {
        if (step == 0) {
            continue;
        }
        const int   e_row = row + step * d_row;
        const int   e_column = column + step * d_column;

        if (!in_bounds(e_row, e_column) || cell_state(e_row, e_column) != EMPTY) {
            continue;
        }

        set_cell(e_row, e_column, player);
        const int   back = run_length(row, column, -d_row, -d_column, player);
        const int   ahead = run_length(row, column, d_row, d_column, player);
        bool        found = false;

        // e must belong to the line, which must have exactly 4 stones and
        // its two ends free.
        if (-back <= step && step <= ahead && 1 + back + ahead == 4) {
            found = is_free(row - (back + 1) * d_row, column - (back + 1) * d_column)
                && is_free(row + (ahead + 1) * d_row, column + (ahead + 1) * d_column);
        }
        set_cell(e_row, e_column, EMPTY);
        if (found) {
            return true;
        }
    }

    return false;
}


int Board::count_free_threes(int row, int column, CellState player) {
    int count = 0;

    set_cell(row, column, player);
    for (const auto &[d_row, d_column] : AXES) {
        if (has_free_three(row, column, d_row, d_column, player)) {
            count++;
        }
    }
    set_cell(row, column, EMPTY);

    return count;
}


bool    Board::is_legal(int row, int column) {
    if (!is_free(row, column)) {
        return false;
    }

    const CellState player = current_player_;

    // Exception of the subject: a double-three made by a capture is allowed.
    if (find_captured(row, column, player).count > 0) {
        return true;
    }

    return count_free_threes(row, column, player) < 2;
}


std::vector<Coordinate> Board::legal_moves() {
    std::vector<Coordinate> moves;

    for (int row = 0; row < NUMBER_OF_CELLS; ++row) {
        for (int column = 0; column < NUMBER_OF_CELLS; ++column) {
            if (is_legal(row, column)) {
                moves.push_back({row, column});
            }
        }
    }

    return moves;
}


std::vector<Coordinate> Board::forbidden_cells() {
    std::vector<Coordinate> cells;

    for (int row = 0; row < NUMBER_OF_CELLS; ++row) {
        for (int column = 0; column < NUMBER_OF_CELLS; ++column) {
            if (cell_state(row, column) == EMPTY && !is_legal(row, column)) {
                cells.push_back({row, column});
            }
        }
    }

    return cells;
}


void    Board::play(int row, int column) {
    if (!is_legal(row, column)) {
        throw illegal_move_error(row, column);
    }
    play_unchecked(row, column);
}
