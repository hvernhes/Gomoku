#include "central_position.hpp"


PlayerSituation check_central_position(
    const Coordinate &cell,
    PlayerSituation &player_situation
) {
    int score = 0;

    const int row = cell.row;
    const int column = cell.column;

    if (
        CENTRAL_FAR <= row && row <= NUMBER_OF_CELLS - 1 - CENTRAL_FAR
        && CENTRAL_FAR <= column && column <= NUMBER_OF_CELLS - 1 - CENTRAL_FAR
    ) {
        score++;
    }

    if (
        CENTRAL_MEDIUM <= row && row <= NUMBER_OF_CELLS - 1 - CENTRAL_MEDIUM
        && CENTRAL_MEDIUM <= column && column <= NUMBER_OF_CELLS - 1 - CENTRAL_MEDIUM
    ) {
        score++;
    }

    if (
        CENTRAL <= row && row <= NUMBER_OF_CELLS - 1 - CENTRAL
        && CENTRAL <= column && column <= NUMBER_OF_CELLS - 1 - CENTRAL
    ) {
        score++;
    }

    player_situation.central_position += score;

    return player_situation;
}
