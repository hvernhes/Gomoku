"""Profile of the opponent: does he take the captures he can make?

One note per move of the human: was a capture possible for him, and did his
move capture? The notes give a smoothed rate over his last opportunities, and
the rate gives the weights that the evaluation uses for his side.
"""
from dataclasses import dataclass

import ai_engine

from src.game.Board import Board
from src.game.Cell import Cell

# Number of last opportunities (turns where a capture was possible) used.
WINDOW = 5
# Rate under which the weights do not move: the "normal" rate (not measured).
NEUTRAL_RATE = 0.5
# Largest factor applied to the weight, reached when the opponent has taken
# every opportunity and is one capture away from winning.
MAX_FACTOR = 2.0
# Fictitious observations added to the count (one taken, one missed): they
# keep the rate near 0.5 while there are few real observations.
PRIOR_TAKEN = 1
PRIOR_MISSED = 1
# 5 captured pairs win the game: while a game goes on, the opponent has taken
# 4 captures at most.
MAX_TAKEN = 4

# Same order as the constructor of ai_engine.HeuristicWeights.
WEIGHT_FIELDS = (
    "three_half_blocked_stones", "three_open_stones",
    "four_blocked_stones", "four_half_blocked_stones", "four_open_stones",
    "five_open_stones",
    "capture_one", "capture_two", "capture_three", "capture_four",
    "stone_capture", "central_position",
)
# The only weight that the profile changes.
ADJUSTED_FIELD = "stone_capture"

# Added before rounding down: a value that is exactly x.5 on paper (6.5) must
# not become 6 because of the last bit of a float.
ROUNDING = 0.5 + 1e-9


@dataclass(frozen=True)
class Note:
    opportunity: bool   # a capture was possible for him
    taken: bool         # and his move captured


class OpponentProfile:

    def __init__(
            self,
            base_weights: ai_engine.HeuristicWeights
    ) -> None:
        # A copy of the values: the profile never changes the base weights.
        self._base = {
            name: getattr(base_weights, name) for name in WEIGHT_FIELDS
        }
        self._notes: list[Note] = []

    def __len__(self) -> int:
        """Number of notes (one per move of the human)."""

        return len(self._notes)

    def reset(self) -> None:
        self._notes.clear()

    def record(
            self,
            board: Board,
            cell: Cell,
            player: int
    ) -> None:
        """Note the move that `player` is about to play. To call BEFORE
        board.play: after it, the captured stones are gone."""

        capture_cells = board.capture_cells(player)
        self._notes.append(Note(
            opportunity=bool(capture_cells),
            taken=(cell.row, cell.column) in capture_cells
        ))

    def forget_last(self) -> None:
        """Remove the note of the last move (the move was undone). Does
        nothing when there is no note: the game must never crash."""

        if self._notes:
            self._notes.pop()

    def _recent_opportunities(self) -> list[Note]:
        opportunities = [note for note in self._notes if note.opportunity]

        return opportunities[-WINDOW:]

    def rate(self) -> float:
        """Smoothed rate: (taken + 1) / (opportunities + 2), on the last
        WINDOW opportunities."""

        recent = self._recent_opportunities()
        taken = sum(note.taken for note in recent)

        return (taken + PRIOR_TAKEN) / (
            len(recent) + PRIOR_TAKEN + PRIOR_MISSED
        )

    def factor(self) -> float:
        """1 up to the neutral rate, then up to MAX_FACTOR, reached at the
        highest rate that a game in progress can give (MAX_TAKEN captures
        taken out of MAX_TAKEN opportunities). Never below 1."""

        rate = self.rate()
        best_case = min(WINDOW, MAX_TAKEN)
        highest = (best_case + PRIOR_TAKEN) / (
            best_case + PRIOR_TAKEN + PRIOR_MISSED
        )
        if rate <= NEUTRAL_RATE or highest <= NEUTRAL_RATE:
            return 1.0
        share = (rate - NEUTRAL_RATE) / (highest - NEUTRAL_RATE)

        return 1.0 + (MAX_FACTOR - 1.0) * min(1.0, share)

    def weights(self) -> ai_engine.HeuristicWeights:
        """A new set of weights: the base ones, with stone_capture raised."""

        values = dict(self._base)
        base = values[ADJUSTED_FIELD]
        values[ADJUSTED_FIELD] = max(base, int(base * self.factor() + ROUNDING))

        return ai_engine.HeuristicWeights(
            *(values[name] for name in WEIGHT_FIELDS)
        )

    def summary(self) -> dict:
        """What the game log will write at each move of the AI."""

        recent = self._recent_opportunities()

        return {
            "opportunities": len(recent),
            "taken": sum(note.taken for note in recent),
            "rate": self.rate(),
            "factor": self.factor(),
            "stone_capture": getattr(self.weights(), ADJUSTED_FIELD),
        }

    def describe_last_note(self, cell: Cell) -> str:
        """One line about the last move noted, to follow the profile in the
        terminal while playing."""

        if not self._notes:
            return ""
        note = self._notes[-1]
        if not note.opportunity:
            result = "no capture possible"
        elif note.taken:
            result = "capture possible, taken"
        else:
            result = "capture possible, missed"

        return f"opponent played ({cell.row}, {cell.column}): {result}"

    def describe(self) -> str:
        """One line for the terminal, to follow the profile while playing."""

        info = self.summary()

        return (
            f"opponent profile: {info['taken']}/{info['opportunities']} "
            f"captures taken, rate {info['rate']:.2f}, "
            f"factor {info['factor']:.2f}, "
            f"stone_capture {info['stone_capture']}"
        )
