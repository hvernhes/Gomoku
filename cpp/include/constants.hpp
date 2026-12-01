#pragma once

# include <array>
# include <utility>


enum   CellState {
    EMPTY,
    BLACK,
    WHITE
};

inline constexpr    std::array<std::pair<int, int>, 4> AXES {{
    {0, 1},
    {1, 0},
    {1, 1},
    {1, -1}
}};

constexpr int NUMBER_OF_CELLS = 19;
constexpr int CENTRAL = 9;
constexpr int CENTRAL_MEDIUM = 7;
constexpr int CENTRAL_FAR = 5;

CellState   opponent_of(CellState);
