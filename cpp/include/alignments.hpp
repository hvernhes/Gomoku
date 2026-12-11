#include <cstddef>
#include <optional>
#include <tuple>
#include <vector>
#include <utility>
#include <algorithm>
#include "constants.hpp"
#include "structures.hpp"


void    get_capture_possibilities(
    const std::vector<std::vector<int>>&,
    const Coordinate,
    const std::pair<int, int>,
    CellState,
    PlayerSituation&
);
std::optional<CellState>    get_cell_state(
    const std::vector<std::vector<int>>&,
    int,
    int
);
std::tuple<std::array<Coordinate, 6>, std::size_t, bool, bool, std::size_t> get_alignment_properties(
    const std::vector<std::vector<int>>&,
    const Coordinate,
    const std::pair<int, int>,
    CellState,
    CellState,
    PlayerSituation&
);
std::tuple<int, bool>   start_of_alignment(
    const std::vector<std::vector<int>>&,
    const Coordinate,
    const std::pair<int, int>,
    CellState
);
bool    same_alignment(
    const Alignment&,
    const Alignment&
);
void  add_alignment(
    std::vector<Alignment>&,
    const std::vector<std::vector<int>>&,
    const Coordinate,
    const std::pair<int, int>,
    CellState,
    CellState,
    bool,
    std::size_t,
    PlayerSituation&
);
void  handle_blocked_adjacent_cell(
    std::vector<Alignment>&,
    const std::vector<std::vector<int>>&,
    const Coordinate,
    const std::pair<int, int>,
    CellState,
    CellState,
    std::optional<Coordinate>,
    PlayerSituation&
);
void  handle_empty_adjacent_cell(
    std::vector<Alignment>&,
    const std::vector<std::vector<int>>&,
    const Coordinate,
    const std::pair<int, int>,
    CellState,
    CellState,
    PlayerSituation&
);
void  handle_same_player_adjacent_cell(
    std::vector<Alignment>&,
    const std::vector<std::vector<int>>&,
    const Coordinate,
    const std::pair<int, int>,
    CellState,
    CellState,
    PlayerSituation&
);
std::vector<Alignment>  get_alignment(
    const std::vector<std::vector<int>>&,
    const Coordinate,
    CellState,
    PlayerSituation&
);
void check_alignment(
    const std::vector<std::vector<int>>&,
    const Coordinate,
    CellState,
    PlayerSituation&
);
