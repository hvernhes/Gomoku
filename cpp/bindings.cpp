#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include <chrono>
#include <stdexcept>
#include "alignments.hpp"
#include "board.hpp"
#include "candidates.hpp"
#include "config.hpp"
#include "captures.hpp"
#include "central_position.hpp"
#include "constants.hpp"
#include "evaluation.hpp"
#include "evaluator.hpp"
#include "move_ordering.hpp"
#include "search.hpp"
#include "structures.hpp"
#include "weights.hpp"

namespace py = pybind11;


int add(int a, int b) {
    return a + b;
}

namespace {

void check_in_bounds(int row, int column) {
    if (!in_bounds(row, column)) {
        throw std::out_of_range("cell outside the board");
    }
}

CellState to_player(int value) {
    if (value != BLACK && value != WHITE) {
        throw std::invalid_argument("player must be 1 (black) or 2 (white)");
    }
    return static_cast<CellState>(value);
}

std::vector<std::pair<int, int>> to_pairs(const CaptureList &list) {
    std::vector<std::pair<int, int>> pairs;

    for (int i = 0; i < list.count; ++i) {
        pairs.emplace_back(list.cells[i].row, list.cells[i].column);
    }
    return pairs;
}

std::vector<std::pair<int, int>> to_pairs(const std::vector<Coordinate> &cells) {
    std::vector<std::pair<int, int>> pairs;

    for (const Coordinate &cell : cells) {
        pairs.emplace_back(cell.row, cell.column);
    }
    return pairs;
}

std::vector<std::pair<int, int>> to_pairs(const CellList &list) {
    std::vector<std::pair<int, int>> pairs;

    for (int i = 0; i < list.count; ++i) {
        pairs.emplace_back(list.cells[i].row, list.cells[i].column);
    }
    return pairs;
}

}  // namespace

PYBIND11_MODULE(ai_engine, module) {
    module.doc() = "Gomoku AI engine";

    module.def("add", &add, "Add two integers");

    py::class_<HeuristicWeights>(module, "HeuristicWeights")
        .def(
            py::init<
                int, int,
                int, int, int,
                int,
                int, int, int, int,
                int, int
            >()
        )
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
                const std::vector<Coordinate>&,
                std::size_t,
                bool,
                int,
                bool
            >())
        .def_readwrite("cells", &Alignment::cells)
        .def_readwrite("stones_count", &Alignment::stones_count)
        .def_readwrite("broken", &Alignment::broken)
        .def_readwrite("free", &Alignment::free)
        .def_readwrite("has_five_potential", &Alignment::has_five_potential);

    py::class_<PlayerSituation>(module, "PlayerSituation")
        .def(py::init<
                std::vector<Alignment>, int, int, std::vector<std::array<Coordinate, 2>>, int
            >())
        .def_readwrite("alignments", &PlayerSituation::alignments)
        .def_readwrite("captured_stones", &PlayerSituation::captured_stones)
        .def_readwrite("possible_captures", &PlayerSituation::possible_captures)
        .def_readwrite("threaten_cells", &PlayerSituation::threaten_cells)
        .def_readwrite("central_position", &PlayerSituation::central_position);

    module.def("evaluate_alignments", &evaluate_alignments, "Give a score to alignments");
    module.def("evaluate_capture_count", &evaluate_capture_count, "Give a score for all executed captures");
    module.def("compute_captures", &compute_captures, "Give a score for all possible captures");
    module.def("compute_player_score", &compute_player_score, "Give a score for a player situation");
    module.def("evaluation", &evaluation, "Evaluate a Gomoku board");

    module.def("get_cell_state", &get_cell_state, "Get the state of a cell");
    module.def("get_alignment_properties", &get_alignment_properties, "Get the properties of an alignment");
    module.def("start_of_alignment", &start_of_alignment, "Find if a cell is a start of an alignment and return direction");
    module.def(
        "add_alignment",
        [](
            std::vector<Alignment> alignments,
            const std::vector<std::vector<int>>& grid,
            Coordinate starting_cell,
            std::pair<int, int> direction,
            CellState player,
            CellState opponent,
            bool first_end_blocked,
            std::size_t empty,
            PlayerSituation& player_situation
        ) {
            add_alignment(
                alignments,
                grid,
                starting_cell,
                direction,
                player,
                opponent,
                first_end_blocked,
                empty,
                player_situation
            );

            return alignments;
        },
        "Add alignment to a list"
    );
    module.def("same_alignment", &same_alignment, "Return if two alignments are similar");
    module.def(
        "handle_blocked_adjacent_cell",
        [](
            std::vector<Alignment> alignments,
            const std::vector<std::vector<int>>& grid,
            Coordinate starting_cell,
            std::pair<int, int> direction,
            CellState player,
            CellState opponent,
            std::optional<Coordinate> adjacent_cell,
            PlayerSituation& player_situation
        ) {
            handle_blocked_adjacent_cell(
                alignments,
                grid,
                starting_cell,
                direction,
                player,
                opponent,
                adjacent_cell,
                player_situation
            );

            return alignments;
        },
        "Handle alignment if adjacent cell is blocked"
    );
    module.def(
        "handle_empty_adjacent_cell",
        [](
            std::vector<Alignment> alignments,
            const std::vector<std::vector<int>>& grid,
            Coordinate starting_cell,
            std::pair<int, int> direction,
            CellState player,
            CellState opponent,
            PlayerSituation& player_situation
        ) {
            handle_empty_adjacent_cell(
                alignments,
                grid,
                starting_cell,
                direction,
                player,
                opponent,
                player_situation
            );

            return alignments;
        },
        "Handle alignment if adjacent cell is empty"
    );
    module.def(
        "handle_same_player_adjacent_cell",
        [](
            std::vector<Alignment> alignments,
            const std::vector<std::vector<int>>& grid,
            Coordinate starting_cell,
            std::pair<int, int> direction,
            CellState player,
            CellState opponent,
            PlayerSituation& player_situation
        ) {
            handle_same_player_adjacent_cell(
                alignments,
                grid,
                starting_cell,
                direction,
                player,
                opponent,
                player_situation
            );

            return alignments;
        },
        "Handle alignment if adjacent cell is same player"
    );
    module.def("get_alignment", &get_alignment, "Get alignments of cell");
    module.def("check_alignment", &check_alignment, "Add alignment in player situation if exists");
    module.def("get_capture_possibilities", &get_capture_possibilities, "Get if an alignment is a possibility of captures");

    // module.def("check_captures", &check_captures, "Get the count of possibilities of capture");

    module.def("check_central_position", &check_central_position, "Get how a position is central or not");

    py::class_<Board>(module, "Board")
        .def(py::init<>())
        .def(py::init<
            const std::array<std::int8_t, BOARD_SIZE>&,
            const std::array<int, 3>&
        >())
        .def("get_cell_state", [](const Board &board, int row, int column) {
            check_in_bounds(row, column);
            return static_cast<int>(board.cell_state(row, column));
        })
        .def("set_cell", [](Board &board, int row, int column, int state) {
            check_in_bounds(row, column);
            if (state < EMPTY || state > WHITE) {
                throw std::invalid_argument("state must be 0, 1 or 2");
            }
            board.set_cell(row, column, static_cast<CellState>(state));
        })
        .def_property(
            "current_player",
            [](const Board &board) {
                return static_cast<int>(board.current_player());
            },
            [](Board &board, int player) {
                board.set_current_player(to_player(player));
            }
        )
        .def("get_captures", [](const Board &board, int player) {
            return board.captures(to_player(player));
        })
        .def("set_captures", [](Board &board, int player, int count) {
            board.set_captures(to_player(player), count);
        })
        .def("history_size", [](const Board &board) {
            return board.history().size();
        })
        .def("history_entry", [](const Board &board, std::size_t index) {
            if (index >= board.history().size()) {
                throw std::out_of_range("history index out of range");
            }
            const Move &move = board.history()[index];
            return std::make_tuple(
                move.cell.row,
                move.cell.column,
                to_pairs(move.captured)
            );
        })
        .def("to_lists", [](const Board &board) {
            std::vector<std::vector<int>> grid(
                NUMBER_OF_CELLS, std::vector<int>(NUMBER_OF_CELLS)
            );

            for (int row = 0; row < NUMBER_OF_CELLS; ++row) {
                for (int column = 0; column < NUMBER_OF_CELLS; ++column) {
                    grid[row][column] = board.cell_state(row, column);
                }
            }
            return grid;
        })
        .def("is_free", &Board::is_free)
        .def("run_length", [](const Board &board, int row, int column, int d_row, int d_column, int player) {
            return board.run_length(row, column, d_row, d_column, to_player(player));
        })
        .def("find_captured", [](const Board &board, int row, int column, int player) {
            check_in_bounds(row, column);
            return to_pairs(board.find_captured(row, column, to_player(player)));
        })
        .def("has_five_through", [](const Board &board, int row, int column) {
            check_in_bounds(row, column);
            return board.has_five_through(row, column);
        })
        .def("can_stop_five", [](Board &board, int row, int column, int player) {
            check_in_bounds(row, column);
            return board.can_stop_five(row, column, to_player(player));
        })
        .def("winner", [](Board &board) {
            return static_cast<int>(board.winner());
        })
        .def("is_full", &Board::is_full)
        .def("count_free_threes", [](Board &board, int row, int column, int player) {
            check_in_bounds(row, column);
            if (board.cell_state(row, column) != EMPTY) {
                throw std::invalid_argument("cell must be empty");
            }
            return board.count_free_threes(row, column, to_player(player));
        })
        .def("is_legal", &Board::is_legal)
        .def("legal_moves", [](Board &board) {
            return to_pairs(board.legal_moves());
        })
        .def("forbidden_cells", [](Board &board) {
            return to_pairs(board.forbidden_cells());
        })
        .def("play", &Board::play)
        .def("play_unchecked", &Board::play_unchecked)
        .def("undo", &Board::undo);

    py::class_<Evaluator>(module, "Evaluator")
        .def(py::init<const HeuristicWeights &>())
        .def("evaluate", [](Evaluator &evaluator, const Board &board, int player) {
            return evaluator.evaluate(board, to_player(player));
        })
        .def("set_opponent_weights", &Evaluator::set_opponent_weights, py::arg("weights"))
        .def("reset_opponent_weights", &Evaluator::reset_opponent_weights)
        .def("opponent_weights", &Evaluator::opponent_weights)
        // Measurement helper: repeats the evaluation in C++ (no Python call
        // in the loop) and returns (seconds, sum of the scores).
        .def("benchmark", [](Evaluator &evaluator, const Board &board, int player, int repetitions) {
            const CellState state = to_player(player);
            double          checksum = 0;
            const auto      start = std::chrono::steady_clock::now();

            for (int i = 0; i < repetitions; ++i) {
                checksum += evaluator.evaluate(board, state);
            }
            const std::chrono::duration<double> elapsed =
                std::chrono::steady_clock::now() - start;
            return std::make_pair(elapsed.count(), checksum);
        });

    module.def(
        "candidate_cells",
        [](const Board &board, int radius) {
            return to_pairs(candidate_cells(board, radius));
        },
        py::arg("board"),
        py::arg("radius") = CANDIDATE_RADIUS,
        "Free cells near a stone, row by row (the centre on an empty board)"
    );
    module.def(
        "capture_cells",
        [](const Board &board, int player) {
            return to_pairs(capture_cells(board, to_player(player)));
        },
        py::arg("board"),
        py::arg("player"),
        "Free cells where the player would capture at least one pair"
    );
    module.def("center_bonus", [](int row, int column) {
        check_in_bounds(row, column);
        return center_bonus(row, column);
    });
    module.def("stone_value", [](const Board &board, int row, int column, int player, const HeuristicWeights &weights) {
        check_in_bounds(row, column);
        return stone_value(board, row, column, to_player(player), weights);
    });
    module.def("score_move", [](const Board &board, int row, int column, const HeuristicWeights &weights) {
        check_in_bounds(row, column);
        return score_move(board, row, column, weights);
    });
    module.def("order_moves", [](const Board &board, const std::vector<std::pair<int, int>> &moves, const HeuristicWeights &weights) {
        if (static_cast<int>(moves.size()) > BOARD_SIZE) {
            throw std::invalid_argument("too many moves");
        }
        CellList list;

        for (const auto &[row, column] : moves) {
            check_in_bounds(row, column);
            list.push_back(row, column);
        }
        order_moves(board, list, weights);
        return to_pairs(list);
    });
    // Measurement helper: the work done at one node of the search (candidates
    // then ordering), repeated in C++. Returns (seconds, checksum).
    module.def("benchmark_move_generation", [](const Board &board, const HeuristicWeights &weights, int radius, int repetitions) {
        long        checksum = 0;
        const auto  start = std::chrono::steady_clock::now();

        for (int i = 0; i < repetitions; ++i) {
            CellList moves = candidate_cells(board, radius);

            order_moves(board, moves, weights);
            checksum += moves.count + moves.cells[0].row;
        }
        const std::chrono::duration<double> elapsed =
            std::chrono::steady_clock::now() - start;
        return std::make_pair(elapsed.count(), checksum);
    });

    py::class_<Config>(module, "Config")
        .def(py::init<>())
        .def_readwrite("depth", &Config::depth)
        .def_readwrite("candidate_radius", &Config::candidate_radius)
        .def_readwrite("top_k_start", &Config::top_k_start)
        .def_readwrite("top_k_step", &Config::top_k_step)
        .def_readwrite("top_k_floor", &Config::top_k_floor)
        .def_readwrite("weights", &Config::weights);
    module.def("load_config", &load_config, py::arg("path"),
        "Read a settings file (gomoku.conf); ValueError if it is not valid");
    module.def("parse_config", &parse_config, py::arg("text"), py::arg("source") = "config",
        "Parse the text of a settings file; ValueError if it is not valid");
    module.def("default_config", []() { return Config(); });

    module.attr("WIN_SCORE") = WIN_SCORE;
    module.attr("EVALUATION_LIMIT") = EVALUATION_LIMIT;

    // Moves explored per node: K = max(floor, start - step * layer); start = 0
    // means every move is explored.
    py::class_<TopK>(module, "TopK")
        .def(
            py::init([](int start, int step, int floor) {
                return TopK{start, step, floor};
            }),
            py::arg("start") = 0,
            py::arg("step") = 0,
            py::arg("floor") = 0
        );

    py::class_<Searcher>(module, "Searcher")
        .def(
            py::init<const HeuristicWeights &, int, bool, TopK>(),
            py::arg("weights"),
            py::arg("radius") = CANDIDATE_RADIUS,
            py::arg("capture_difference") = false,
            py::arg("top_k") = TopK()
        )
        .def("best_move", [](Searcher &searcher, Board &board, int depth) -> py::object {
            const auto  move = searcher.best_move(board, depth);

            if (!move) {
                return py::none();
            }
            return py::make_tuple(move->row, move->column);
        })
        .def("score", [](Searcher &searcher, Board &board, int depth, int ai_player) {
            if (depth < 0) {
                throw std::invalid_argument("depth must not be negative");
            }
            return searcher.score(board, depth, to_player(ai_player));
        })
        .def("set_opponent_weights", &Searcher::set_opponent_weights, py::arg("weights"))
        .def("reset_opponent_weights", &Searcher::reset_opponent_weights)
        .def("stats", [](const Searcher &searcher) {
            return std::make_pair(searcher.stats().nodes, searcher.stats().evaluations);
        })
        .def("root_scores", [](const Searcher &searcher) {
            std::vector<std::tuple<int, int, double>> scores;

            for (const RootScore &root : searcher.root_scores()) {
                scores.emplace_back(root.cell.row, root.cell.column, root.score);
            }
            return scores;
        });
}
