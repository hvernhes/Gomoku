#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include "alignments.hpp"
#include "captures.hpp"
#include "central_position.hpp"
#include "constants.hpp"
#include "evaluation.hpp"
#include "structures.hpp"
#include "weights.hpp"

namespace py = pybind11;


int add(int a, int b) {
    return a + b;
}

PYBIND11_MODULE(ai_engine, module) {
    module.doc() = "Gomoku AI engine";

    module.def("add", &add, "Add two integers");

    py::class_<HeuristicWeights>(module, "HeuristicWeights")
        .def(
            py::init<
                int, int, int,
                int, int, int,
                int,
                int, int, int, int, int,
                int, int
            >()
        )
        .def_readwrite("three_blocked_stones", &HeuristicWeights::three_blocked_stones)
        .def_readwrite("three_half_blocked_stones", &HeuristicWeights::three_half_blocked_stones)
        .def_readwrite("three_open_stones", &HeuristicWeights::three_open_stones)
        .def_readwrite("four_blocked_stones", &HeuristicWeights::four_blocked_stones)
        .def_readwrite("four_half_blocked_stones", &HeuristicWeights::four_half_blocked_stones)
        .def_readwrite("four_open_stones", &HeuristicWeights::four_open_stones)
        .def_readwrite("five_open_stones", &HeuristicWeights::five_open_stones)
        .def_readwrite("capture_one", &HeuristicWeights::capture_one)
        .def_readwrite("capture_two", &HeuristicWeights::capture_two)
        .def_readwrite("capture_three", &HeuristicWeights::capture_three)
        .def_readwrite("capture_four", &HeuristicWeights::capture_four)
        .def_readwrite("capture_five", &HeuristicWeights::capture_five)
        .def_readwrite("stone_capture", &HeuristicWeights::stone_capture)
        .def_readwrite("central_position", &HeuristicWeights::central_position);

    py::enum_<CellState>(module, "CellState")
        .value("EMPTY", EMPTY)
        .value("BLACK", BLACK)
        .value("WHITE", WHITE);

    module.def("opponent_of", &opponent_of, "Find the opponent of a player");

    py::class_<Coordinate>(module, "Coordinate")
        .def(py::init<int, int>())
        .def_readwrite("row", &Coordinate::row)
        .def_readwrite("column", &Coordinate::column);

    py::class_<Alignment>(module, "Alignment")
        .def(py::init<
                std::vector<Coordinate>, bool, int
            >())
        .def_readwrite("cells", &Alignment::cells)
        .def_readwrite("broken", &Alignment::broken)
        .def_readwrite("free", &Alignment::free);

    py::class_<PlayerSituation>(module, "PlayerSituation")
        .def(py::init<
                std::vector<Alignment>, int, int, int
            >())
        .def_readwrite("alignments", &PlayerSituation::alignments)
        .def_readwrite("captured_stones", &PlayerSituation::captured_stones)
        .def_readwrite("possible_captures", &PlayerSituation::possible_captures)
        .def_readwrite("central_position", &PlayerSituation::central_position);

    module.def("evaluate_alignments", &evaluate_alignments, "Give a score to alignments");
    module.def("evaluate_capture_count", &evaluate_capture_count, "Give a score for all executed captures");
    module.def("compute_captures", &compute_captures, "Give a score for all possible captures");
    module.def("compute_player_score", &compute_player_score, "Give a score for a player situation");
    module.def("evaluation", &evaluation, "Evaluate a Gomoku board");

    module.def("get_cell_state", &get_cell_state, "Get the state of a cell");
    module.def("get_alignment_properties", &get_alignment_properties, "Get the properties of an alignment");
    module.def("start_of_alignment", &start_of_alignment, "Find if a cell is a start of an alignment and return direction");
    module.def("add_alignment", &add_alignment, "Add alignment to a list");
    module.def("same_alignment", &same_alignment, "Return if two alignments are similar");
    module.def("handle_blocked_adjacent_cell", &handle_blocked_adjacent_cell, "Handle alignment if adjacent cell is blocked");
    module.def("handle_empty_adjacent_cell", &handle_empty_adjacent_cell, "Handle alignment if adjacent cell is empty");
    module.def("handle_same_player_adjacent_cell", &handle_same_player_adjacent_cell, "Handle alignment if adjacent cell is same player");
    module.def("get_alignment", &get_alignment, "Get alignments of cell");
    module.def("check_alignment", &check_alignment, "Add alignment in player situation if exists");

    module.def("get_capture_possibilities", &get_capture_possibilities, "Get if an alignment is a possibility of captures");
    module.def("check_captures", &check_captures, "Get the count of possibilities of capture");

    module.def("check_central_position", &check_central_position, "Get how a position is central or not");
}
