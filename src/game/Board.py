"""Gomoku board: a thin Python wrapper around the C++ board (ai_engine.Board).

The state and the rules live in the C++ board. This class keeps the interface
of the old Python board (kept as PythonBoard.py, the reference of the C++
version) so that the interface, GameState, the log and the tests do not have
to change. `grid`, `captures` and `history` are small view objects: reading
and writing them goes straight to the C++ board, so `board.grid[row][col] =
BLACK` still sets a stone.
"""
from collections.abc import MutableMapping, Sequence

import ai_engine

from board import (
    BLACK,
    EMPTY,
    NUMBER_OF_CELLS,
    WHITE
)
from src.game.Cell import Cell

PLAYERS = (BLACK, WHITE)


def _normalize(index: int, size: int) -> int:
    """Negative indexes count from the end, like in a list."""

    if index < 0:
        index += size
    if not 0 <= index < size:
        raise IndexError("index out of range")

    return index


class RowView:
    """One row of the grid. Reads and writes go to the C++ board."""

    __slots__ = ("_core", "_row")

    def __init__(self, core: ai_engine.Board, row: int) -> None:
        self._core = core
        self._row = row

    def __len__(self) -> int:
        return NUMBER_OF_CELLS

    def __getitem__(self, index):
        if isinstance(index, slice):
            return [
                self._core.get_cell_state(self._row, column)
                for column in range(*index.indices(NUMBER_OF_CELLS))
            ]

        return self._core.get_cell_state(
            self._row,
            _normalize(index, NUMBER_OF_CELLS)
        )

    def __setitem__(self, index, value) -> None:
        if isinstance(index, slice):
            columns = range(*index.indices(NUMBER_OF_CELLS))
            values = list(value)
            if len(values) != len(columns):
                raise ValueError("a row has a fixed size")
            for column, state in zip(columns, values):
                self._core.set_cell(self._row, column, state)
        else:
            self._core.set_cell(
                self._row,
                _normalize(index, NUMBER_OF_CELLS),
                value
            )

    def __iter__(self):
        for column in range(NUMBER_OF_CELLS):
            yield self._core.get_cell_state(self._row, column)

    def __eq__(self, other) -> bool:
        try:
            return list(self) == list(other)
        except TypeError:
            return NotImplemented

    __hash__ = None

    def __repr__(self) -> str:
        return repr(list(self))


class GridView:
    """The grid as a list of rows (`grid[row][column]`)."""

    __slots__ = ("_core",)

    def __init__(self, core: ai_engine.Board) -> None:
        self._core = core

    def __len__(self) -> int:
        return NUMBER_OF_CELLS

    def __getitem__(self, index):
        if isinstance(index, slice):
            return [
                RowView(self._core, row)
                for row in range(*index.indices(NUMBER_OF_CELLS))
            ]

        return RowView(self._core, _normalize(index, NUMBER_OF_CELLS))

    def __iter__(self):
        for row in range(NUMBER_OF_CELLS):
            yield RowView(self._core, row)

    def __eq__(self, other) -> bool:
        try:
            return [list(row) for row in self] == [list(row) for row in other]
        except TypeError:
            return NotImplemented

    __hash__ = None

    def __repr__(self) -> str:
        return repr([list(row) for row in self])


class CapturesView(MutableMapping):
    """Stones captured BY each player: {BLACK: n, WHITE: n}."""

    def __init__(self, core: ai_engine.Board) -> None:
        self._core = core

    def __getitem__(self, player):
        if player not in PLAYERS:
            raise KeyError(player)

        return self._core.get_captures(player)

    def __setitem__(self, player, count) -> None:
        if player not in PLAYERS:
            raise KeyError(player)
        self._core.set_captures(player, count)

    def __delitem__(self, player) -> None:
        raise TypeError("captures cannot be deleted")

    def __iter__(self):
        return iter(PLAYERS)

    def __len__(self) -> int:
        return len(PLAYERS)

    def __repr__(self) -> str:
        return repr(dict(self))


class HistoryView(Sequence):
    """The moves played, oldest first: (row, column, [captured Cell, ...])."""

    def __init__(self, core: ai_engine.Board) -> None:
        self._core = core

    def __len__(self) -> int:
        return self._core.history_size()

    def __getitem__(self, index):
        size = len(self)
        if isinstance(index, slice):
            return [self[i] for i in range(*index.indices(size))]

        row, column, captured = self._core.history_entry(
            _normalize(index, size)
        )

        return (row, column, [Cell(r, c) for r, c in captured])

    def __eq__(self, other) -> bool:
        try:
            return list(self) == list(other)
        except TypeError:
            return NotImplemented

    __hash__ = None

    def __repr__(self) -> str:
        return repr(list(self))


class Board:
    def __init__(
            self
    ) -> None:
        self._core = ai_engine.Board()
        self._grid = GridView(self._core)
        self._captures = CapturesView(self._core)
        self._history = HistoryView(self._core)

    @property
    def grid(self) -> GridView:
        return self._grid

    @property
    def current_player(self) -> int:
        return self._core.current_player

    @current_player.setter
    def current_player(self, player: int) -> None:
        self._core.current_player = player

    @property
    def captures(self) -> CapturesView:
        return self._captures

    @captures.setter
    def captures(self, counts: dict[int, int]) -> None:
        for player in PLAYERS:
            self._core.set_captures(player, counts[player])

    @property
    def history(self) -> HistoryView:
        return self._history

    def play(
            self,
            cell: Cell
    ) -> None:
        self._core.play(cell.row, cell.column)

    def undo(
            self
    ) -> None:
        self._core.undo()

    def get_cell_state(
            self,
            cell: Cell
    ) -> int:
        return self._core.get_cell_state(cell.row, cell.column)

    def is_full(
            self
    ) -> bool:
        return self._core.is_full()

    def is_legal(
            self,
            cell: Cell
    ) -> bool:
        return self._core.is_legal(cell.row, cell.column)

    def legal_moves(
            self
    ) -> list[Cell]:
        return [Cell(row, col) for row, col in self._core.legal_moves()]

    def capture_cells(
            self,
            player: int
    ) -> set[tuple[int, int]]:
        """Free cells where `player` would capture at least one pair (a move
        that captures is always legal). Computed in C++."""

        return set(ai_engine.capture_cells(self._core, player))

    def forbidden_cells(
            self
    ) -> list[tuple[int, int]]:
        """Free cells where the current player may not play (double-three)."""

        return self._core.forbidden_cells()

    def winner(
            self
    ) -> int | None:
        """BLACK, WHITE or None (no winner), seen from the last move."""

        return self._core.winner() or None

    def has_five_through(
            self,
            row: int,
            col: int
    ) -> bool:
        return self._core.has_five_through(row, col)

    def evaluate(
            self,
            evaluator: ai_engine.Evaluator,
            player: int
    ) -> float:
        """Score of the position for `player`, computed in C++ (no grid
        conversion): positive means good for `player`."""

        return evaluator.evaluate(self._core, player)

    def best_move(
            self,
            searcher: ai_engine.Searcher,
            depth: int
    ) -> Cell | None:
        """Best move of the current player, searched in C++ (minimax with
        alpha-beta), or None if he has no legal move. The board is left as
        it was."""

        move = searcher.best_move(self._core, depth)

        return None if move is None else Cell(*move)

    def to_lists(
            self
    ) -> list[list[int]]:
        """A copy of the grid as a real list of lists (fast, in one call)."""

        return self._core.to_lists()

    # Helpers of the old Python board, used by the move ordering and the tests.

    def _is_free(
            self,
            cell: Cell
    ) -> bool:
        return self._core.is_free(cell.row, cell.column)

    def _run_length(
            self,
            row: int,
            col: int,
            d_row: int,
            d_col: int,
            player: int
    ) -> int:
        return self._core.run_length(row, col, d_row, d_col, player)

    def _find_captured(
            self,
            cell: Cell,
            player: int
    ) -> list[Cell]:
        return [
            Cell(row, col)
            for row, col in self._core.find_captured(
                cell.row,
                cell.column,
                player
            )
        ]

    def _count_free_threes(
            self,
            row: int,
            col: int,
            player: int
    ) -> int:
        return self._core.count_free_threes(row, col, player)

    def _can_stop_five(
            self,
            five_row: int,
            five_col: int,
            five_player: int
    ) -> bool:
        return self._core.can_stop_five(five_row, five_col, five_player)

    def __str__(
            self
    ) -> str:

        symbols = {
            EMPTY: ".",
            BLACK: "X",
            WHITE: "O"
        }

        return "\n".join(
            " ".join(symbols[cell] for cell in line)
            for line in self.to_lists()
        )
