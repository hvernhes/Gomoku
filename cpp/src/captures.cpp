#include "captures.hpp"
#include "constants.hpp"
#include "alignments.hpp"
#include <array>
#include <iostream>


// int get_capture_possibilities(
//     const std::vector<std::vector<int>> &grid,
//     const Coordinate starting_cell,
//     CellState player
// ) {
//     int                 count = 0;
//     const auto          opponent = opponent_of(player);
//     std::array<int, 2>  signs = {-1, 1};

//     for (const auto sign : signs) {
//         for (const auto direction : AXES) {
//             bool    valid_direction = true;

//             for (int i = 1; i < 4; i++) {
//                 const auto  next_cell = get_cell_state(
//                     grid,
//                     starting_cell.row + i * sign * direction.first,
//                     starting_cell.column + i * sign * direction.second
//                 );

//                 if (!next_cell) {
//                     valid_direction = false;
//                     break;
//                 }

//                 if (i == 1 || i == 2) {
//                     if (*next_cell != opponent) {
//                         valid_direction = false;
//                         break;
//                     }
//                 }

//                 else {
//                     if (*next_cell != EMPTY) {
//                         valid_direction = false;
//                         break;
//                     }
//                 }
//             }
//             if (valid_direction) {
//                 count++;
//             }
//         }
//     }

//     return count;
// }


// PlayerSituation check_captures(
//     const std::vector<std::vector<int>> &grid,
//     const Coordinate cell,
//     CellState player,
//     PlayerSituation &player_situation
// ) {
//     player_situation.possible_captures += get_capture_possibilities(
//         grid,
//         cell,
//         player
//     );

//     return player_situation;
// }
