#include <cstddef>
#include <optional>
#include <tuple>
#include <vector>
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
std::tuple<std::vector<Coordinate>, bool, bool> get_alignment_properties(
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
std::vector<Alignment>  add_alignment(
    std::vector<Alignment>&,
    const std::vector<std::vector<int>>&,
    const Coordinate,
    const std::pair<int, int>,
    CellState,
    CellState,
    bool,
    PlayerSituation&
);
std::vector<Alignment>  handle_blocked_adjacent_cell(
    std::vector<Alignment>&,
    const std::vector<std::vector<int>>&,
    const Coordinate,
    const std::pair<int, int>,
    CellState,
    CellState,
    std::optional<Coordinate>,
    PlayerSituation&
);
std::vector<Alignment>  handle_empty_adjacent_cell(
    std::vector<Alignment>&,
    const std::vector<std::vector<int>>&,
    const Coordinate,
    const std::pair<int, int>,
    CellState,
    CellState,
    PlayerSituation&
);
std::vector<Alignment>  handle_same_player_adjacent_cell(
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
PlayerSituation check_alignment(
    const std::vector<std::vector<int>>&,
    const Coordinate,
    CellState,
    PlayerSituation&
);
