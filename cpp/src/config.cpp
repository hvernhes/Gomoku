#include <cerrno>
#include <climits>
#include <cstdlib>
#include <fstream>
#include <map>
#include <set>
#include <sstream>
#include <stdexcept>
#include "config.hpp"
#include "constants.hpp"


namespace {

constexpr int   MAX_DEPTH = 32;
// A node cannot have more moves than the board has cells.
constexpr int   MAX_MOVES = NUMBER_OF_CELLS * NUMBER_OF_CELLS;
// 400 alignments of 1 000 000 stay far below the limit of an int.
constexpr int   MAX_WEIGHT = 1'000'000;


struct Setting {
    int *field;
    int minimum;
    int maximum;
};


std::string trim(const std::string &text) {
    const char          *spaces = " \t\r\n";
    const std::size_t   first = text.find_first_not_of(spaces);

    if (first == std::string::npos) {
        return "";
    }

    return text.substr(first, text.find_last_not_of(spaces) - first + 1);
}


[[noreturn]] void   fail(
    const std::string &source,
    int line,
    const std::string &message
) {
    throw std::invalid_argument(
        source + ":" + std::to_string(line) + ": " + message
    );
}


int parse_integer(const std::string &value, const std::string &source, int line) {
    char        *end = nullptr;

    errno = 0;
    const long  number = std::strtol(value.c_str(), &end, 10);

    if (end == value.c_str() || *end != '\0') {
        fail(source, line, "'" + value + "' is not an integer");
    }
    if (errno == ERANGE || number < INT_MIN || number > INT_MAX) {
        fail(source, line, "'" + value + "' is out of range");
    }

    return static_cast<int>(number);
}

}  // namespace


Config  parse_config(const std::string &text, const std::string &source) {
    Config                              config;
    const std::map<std::string, Setting>    settings = {
        {"depth", {&config.depth, 1, MAX_DEPTH}},
        {"candidate_radius", {&config.candidate_radius, 0, NUMBER_OF_CELLS - 1}},
        {"top_k_start", {&config.top_k_start, 0, MAX_MOVES}},
        {"top_k_step", {&config.top_k_step, 0, MAX_MOVES}},
        {"top_k_floor", {&config.top_k_floor, 0, MAX_MOVES}},
        {"three_blocked_stones", {&config.weights.three_blocked_stones, 0, MAX_WEIGHT}},
        {"three_half_blocked_stones", {&config.weights.three_half_blocked_stones, 0, MAX_WEIGHT}},
        {"three_open_stones", {&config.weights.three_open_stones, 0, MAX_WEIGHT}},
        {"four_blocked_stones", {&config.weights.four_blocked_stones, 0, MAX_WEIGHT}},
        {"four_half_blocked_stones", {&config.weights.four_half_blocked_stones, 0, MAX_WEIGHT}},
        {"four_open_stones", {&config.weights.four_open_stones, 0, MAX_WEIGHT}},
        {"five_open_stones", {&config.weights.five_open_stones, 0, MAX_WEIGHT}},
        {"capture_one", {&config.weights.capture_one, 0, MAX_WEIGHT}},
        {"capture_two", {&config.weights.capture_two, 0, MAX_WEIGHT}},
        {"capture_three", {&config.weights.capture_three, 0, MAX_WEIGHT}},
        {"capture_four", {&config.weights.capture_four, 0, MAX_WEIGHT}},
        {"capture_five", {&config.weights.capture_five, 0, MAX_WEIGHT}},
        {"stone_capture", {&config.weights.stone_capture, 0, MAX_WEIGHT}},
        {"central_position", {&config.weights.central_position, 0, MAX_WEIGHT}},
    };
    std::set<std::string>               seen;
    std::istringstream                  stream(text);
    std::string                         line;
    int                                 number = 0;

    while (std::getline(stream, line)) {
        number++;

        // Anything after "#" is a comment.
        const std::size_t   comment = line.find('#');
        if (comment != std::string::npos) {
            line.erase(comment);
        }
        line = trim(line);
        if (line.empty()) {
            continue;
        }

        const std::size_t   equal = line.find('=');
        if (equal == std::string::npos) {
            fail(source, number, "expected \"key = value\"");
        }
        const std::string   key = trim(line.substr(0, equal));
        const std::string   value = trim(line.substr(equal + 1));

        if (key.empty() || value.empty()) {
            fail(source, number, "expected \"key = value\"");
        }
        const auto  setting = settings.find(key);
        if (setting == settings.end()) {
            fail(source, number, "unknown key '" + key + "'");
        }
        if (!seen.insert(key).second) {
            fail(source, number, "key '" + key + "' is given twice");
        }

        const int   integer = parse_integer(value, source, number);
        if (integer < setting->second.minimum || integer > setting->second.maximum) {
            fail(
                source,
                number,
                key + " must be between " + std::to_string(setting->second.minimum)
                + " and " + std::to_string(setting->second.maximum)
            );
        }
        *setting->second.field = integer;
    }

    return config;
}


Config  load_config(const std::string &path) {
    std::ifstream   file(path);

    if (!file) {
        throw std::runtime_error("cannot read " + path);
    }
    std::ostringstream  content;

    content << file.rdbuf();

    return parse_config(content.str(), path);
}
