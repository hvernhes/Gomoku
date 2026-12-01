#include "structures.hpp"
#include "constants.hpp"
#include "weights.hpp"


int evaluate_alignments(
    const std::vector<Alignment>&,
    const HeuristicWeights&
);
int evaluate_capture_count(
    int,
    const HeuristicWeights&
);
int compute_captures(
    int,
    const HeuristicWeights&
);
int compute_player_score(
    const PlayerSituation&,
    const HeuristicWeights&
);
PlayerSituation player_evaluation(
    CellState,
    const std::vector<std::vector<int>>&,
    const Coordinate,
    PlayerSituation&
);
float evaluation(
    const std::vector<std::vector<int>>&,
    const HeuristicWeights&,
    const std::array<int, 2>&,
    CellState
);
