#pragma once

# include <string>
# include "weights.hpp"


// Settings of the AI, read from gomoku.conf. The values of a missing key are
// the defaults below (the same as in gomoku.conf).
struct Config {
    // Search.
    int                 depth = 4;
    int                 candidate_radius = 1;

    // Moves explored per node: K = max(top_k_floor, top_k_start - top_k_step
    // * layer), layer = moves played since the root. top_k_start = 0 means
    // every move is explored (see TopK in search.hpp).
    int                 top_k_start = 0;
    int                 top_k_step = 0;
    int                 top_k_floor = 0;

    // Weights of the evaluation (used by the game's search).
    HeuristicWeights    weights = {
        5, 10, 50,                          // three: blocked, half, open
        40, 200, 2000,                      // four: blocked, half, open
        100000,                             // five
        10, 100, 500, 1000,                 // capture counts
        300,                                // stone capture
        1                                   // central position
    };
};


// Parses the text of a settings file ("key = value" lines, "#" comments).
// `source` names the file in the error messages. Throws std::invalid_argument
// (message "source:line: reason") for a line that is not "key = value", an
// unknown or repeated key, a value that is not an integer, or a value outside
// the limits of its key.
Config  parse_config(const std::string &text, const std::string &source);

// Reads and parses a file. Throws std::runtime_error if it cannot be read,
// std::invalid_argument if it is not valid (see parse_config).
Config  load_config(const std::string &path);
