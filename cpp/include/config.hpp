#pragma once

# include <string>
# include "weights.hpp"


// Settings of the AI, read from gomoku.conf. The values of a missing key are
// the defaults below (the same as in gomoku.conf).
struct Config {
    // Search.
    int                 depth = 4;
    int                 candidate_radius = 1;

    // Weights of the evaluation. Read and checked, but the game does not use
    // them yet (it still takes its weights from heuristic.py).
    HeuristicWeights    weights = {
        5, 10, 50,                          // three: blocked, half, open
        40, 200, 2000,                      // four: blocked, half, open
        100000,                             // five
        10, 100, 500, 1000, 100000,         // capture counts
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
