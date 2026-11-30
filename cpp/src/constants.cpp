#include <constants.hpp>


CellState   opponent_of(CellState player) {
    if (player == BLACK) {
        return (WHITE);
    }

    return (BLACK);
}
