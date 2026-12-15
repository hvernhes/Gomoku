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
float get_capture_threat_rate(
    const std::array<Coordinate, 2>&,
    const std::vector<Alignment>&
);
int compute_captures(
    const HeuristicWeights&,
    const std::vector<std::array<Coordinate, 2>>&,
    const std::vector<Alignment>&
);
int compute_player_score(
    const PlayerSituation&,
    const HeuristicWeights&,
    const std::vector<Alignment>&
);
void player_evaluation(
    CellState,
    const std::vector<std::vector<int>>&,
    const Coordinate,
    PlayerSituation&
);
float evaluation(
    const std::vector<std::vector<int>>&,
    const HeuristicWeights&,
    const HeuristicWeights&,
    const std::array<int, 2>&,
    CellState
);
