#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include "alignments.hpp"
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

    module.def("evaluate_alignments", &evaluate_alignments, "Give a score to alignments");
    module.def("get_cell_state", &get_cell_state, "Get the state of a cell");
    module.def("get_alignment_properties", &get_alignment_properties, "Get the properties of an alignment");
    module.def("start_of_alignment", &start_of_alignment, "Find if a cell is a start of an alignment and return direction");
    module.def("add_alignment", &add_alignment, "Add alignment to a list");
    module.def("same_alignment", &same_alignment, "Return if two alignments are similar");
}
