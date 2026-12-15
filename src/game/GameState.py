import os
import time
from dataclasses import dataclass, field
import ai_engine
from board_constants import BLACK, WHITE
from src.game.Board import Board
from src.game.Cell import Cell
from src.game.opponent_profile import OpponentProfile
from src.helpers.computation import (
    compute_forbidden,
    compute_result
)
from src.helpers.config import load_config
from src.helpers.game_log import (
    new_log_path,
    save_game_log
)
from src.helpers.initialisation import initialize_game
from src.helpers.openings import STANDARD, Opening, pick_opening
from src.helpers.ui_helpers import BLITZ_SECONDS, LEVELS

# The suggestion always uses the strongest level, whatever the level of the AI.
HINT_DEPTH = LEVELS[-1][1]

# With GOMOKU_SHOW_PROFILE set, the profile of the opponent is printed in the
# terminal (the note of each move of the human, the weights at each AI turn).
SHOW_PROFILE = bool(os.environ.get("GOMOKU_SHOW_PROFILE"))


def _opponent(
        player: int
) -> int:

    return WHITE if player == BLACK else BLACK


@dataclass
class GameState:
    board: Board
    result: str | int | None
    forbidden: list[tuple[int, int]]
    ai_times: list[float]   # thinking time of the AI for each move (s)
    log_path: str
    ai_player: int | None   # colour of the AI, None in hotseat
    depth: int              # search depth of the AI (written in the log)
    searcher: ai_engine.Searcher   # C++ search (AI and move suggestion)
    # Move suggestion: the suggested cell while the board has not changed,
    # the time of the last suggestion, and the pending request.
    hint: tuple[int, int] | None = None
    hint_time: float | None = None
    hint_requested: bool = False
    # Profile of the human (captures he takes) : None in hotseat. profile_log
    # keeps the profile before each AI move, for the game log (like ai_times).
    profile: OpponentProfile | None = None
    profile_log: list[dict] = field(default_factory=list)
    # Start rule (Standard, Pro, Swap, Swap2) and the opening drawn for it: its
    # moves are the first moves of the game (None: the board started empty).
    opening_rule: str = STANDARD
    opening: Opening | None = None
    # Blitz clock: seconds allowed for each move (None: no clock). Whoever has
    # to move, human or AI, loses when the limit is passed; timed_out is the
    # colour that lost on time.
    turn_limit: float | None = None
    timed_out: int | None = None
    # The clock of the current turn: when it started, and the number of moves
    # on the board at that moment (a different number = a new turn).
    _turn_start: float = field(default=0.0, init=False, repr=False)
    _clock_moves: int = field(default=0, init=False, repr=False)

    @classmethod
    def new(
            cls,
            ai_player: int | None,
            config: ai_engine.Config | None = None,
            opening_rule: str = STANDARD,
            blitz: bool = False
    ) -> "GameState":
        """New game. `config`: the settings (depth, radius of the candidate
        cells, top-K, heuristic weights); by default the ones of gomoku.conf.
        `opening_rule`: the start rule; with Pro, Swap or Swap2 the game starts
        after an opening drawn from openings/ (it is White's turn). `blitz`:
        every move must be played within BLITZ_SECONDS."""

        if config is None:
            config = load_config()
        board, result, forbidden = initialize_game()
        # One searcher for the whole game: it keeps nothing between two
        # searches. Also in hotseat: it gives the move suggestions.
        searcher = ai_engine.Searcher(
            config.weights,
            config.candidate_radius,
            top_k=ai_engine.TopK(
                config.top_k_start,
                config.top_k_step,
                config.top_k_floor
            )
        )

        # The profile only exists against the AI.
        profile = (
            OpponentProfile(config.weights) if ai_player is not None else None
        )

        state = cls(
            board,
            result,
            forbidden,
            [],
            new_log_path(),
            ai_player,
            config.depth,
            searcher,
            profile=profile,
            opening_rule=opening_rule,
            turn_limit=BLITZ_SECONDS if blitz else None
        )
        state._start_opening()
        state._start_clock()

        return state

    @property
    def opening_length(self) -> int:
        """Moves of the opening at the start of the game (0 for Standard)."""

        return 0 if self.opening is None else len(self.opening.moves)

    def _start_opening(
            self
    ) -> None:
        """Play the opening of the chosen rule on an empty board. Nothing for
        Standard, and no failure when the rule has no usable file or when an
        opening cannot be played: the game then starts on an empty board."""

        self.opening = None
        opening = pick_opening(self.opening_rule)
        if opening is None:
            return
        board = Board()
        try:
            for row, column in opening.moves:
                board.play(Cell(row, column))
        except ValueError:
            return
        self.board = board
        self.opening = opening
        self.refresh()

    def can_undo(
            self
    ) -> bool:
        """There is a move to take back: the moves of the opening are not, and
        a game lost on time is over (taking a move back would not undo it)."""

        return (
            len(self.board.history) > self.opening_length
            and self.timed_out is None
        )

    def _start_clock(
            self,
            now: float | None = None
    ) -> None:
        """A new turn starts now: the clock of the move restarts."""

        self._turn_start = time.perf_counter() if now is None else now
        self._clock_moves = len(self.board.history)

    def time_left(
            self,
            now: float | None = None
    ) -> float | None:
        """Seconds left to play the move; None without a clock or when the
        game is over."""

        if self.turn_limit is None or self.result is not None:
            return None
        if now is None:
            now = time.perf_counter()

        return max(0.0, self.turn_limit - (now - self._turn_start))

    def update_clock(
            self,
            now: float | None = None
    ) -> None:
        """Called once per frame. A different number of moves on the board
        means a new turn: the clock restarts, and a move that arrived after
        the limit loses (the search of the AI cannot be interrupted, so its
        late move is noticed only when it is played). Otherwise, the player to
        move loses when the limit is passed. `now` is for the tests."""

        if self.turn_limit is None or self.result is not None:
            return
        if now is None:
            now = time.perf_counter()

        moves = len(self.board.history)
        late = now - self._turn_start > self.turn_limit
        if moves != self._clock_moves:
            played = moves > self._clock_moves
            self._start_clock(now)
            if played and late:
                self._time_out(_opponent(self.board.current_player))
        elif late:
            self._time_out(self.board.current_player)

    def _time_out(
            self,
            loser: int
    ) -> None:
        """`loser` ran out of time: the other colour wins."""

        self.timed_out = loser
        self.hint_requested = False
        self.refresh()

    def is_ai_turn(
            self
    ) -> bool:
        """It is the AI's turn: the game is running and the player to move
        has the AI's colour (never in hotseat, where ai_player is None)."""

        return (
            self.ai_player is not None
            and self.result is None
            and self.board.current_player == self.ai_player
        )

    def play_human(
            self,
            cell: Cell
    ) -> None:
        """Play the human's move. The profile notes it BEFORE: after the
        move, the captured stones are gone."""

        if self.profile is not None and self.board.is_legal(cell):
            self.profile.record(self.board, cell, self.board.current_player)
            if SHOW_PROFILE:
                print(self.profile.describe_last_note(cell), flush=True)
        self.board.play(cell)

    def undo_for_human(
            self
    ) -> None:
        """Take back the last move; if the turn goes back to the AI, take back
        its move too, so that it is the human's turn (otherwise the AI would
        play the same thing again at once). The thinking time of an undone AI
        move is removed as well: the "Moves" counter, the last time, the
        average and the log only count the moves still on the board."""

        if not self.can_undo():
            return
        self._undo_one()
        if (
            self.ai_player is not None
            and self.board.current_player == self.ai_player
            and self.can_undo()
        ):
            self._undo_one()

    def _undo_one(
            self
    ) -> None:
        """Take back one move. After the undo, the turn goes back to the colour
        that had played it: if it is the AI's, it was an AI move and its time
        goes with it. Otherwise it was a human move and the note of the
        profile goes with it."""

        self.board.undo()
        # The profile logged before an AI move that is no longer on the board.
        while (
            self.profile_log
            and self.profile_log[-1]["move"] > len(self.board.history)
        ):
            self.profile_log.pop()
        if self.ai_player is None:
            return
        if self.board.current_player == self.ai_player:
            if self.ai_times:
                self.ai_times.pop()
        elif self.profile is not None:
            self.profile.forget_last()

    def save_log(
            self
    ) -> None:

        save_game_log(
            self.log_path,
            self.board,
            self.ai_player,
            self.ai_times,
            self.depth,
            self.profile_log,
            None if self.opening is None else self.opening.label,
            self.turn_limit,
            self.timed_out
        )

    def restart(
            self
    ) -> None:
        """The finished game is saved before it is replaced."""

        self.save_log()
        self.board = Board()
        self.ai_times = []
        self.profile_log = []
        if self.profile is not None:
            self.profile.reset()
        self.searcher.reset_opponent_weights()
        self.hint = None
        self.hint_time = None
        self.hint_requested = False
        self.log_path = new_log_path()
        self.timed_out = None
        # A new opening of the same rule (none for Standard).
        self._start_opening()
        self._start_clock()

    def refresh(
            self
    ) -> None:
        """Recompute the result and the forbidden cells after a change."""

        # The position changed: the suggestion no longer applies.
        self.hint = None
        self.result = compute_result(self.board)
        # A game lost on time stays lost: the board has no winner.
        if self.result is None and self.timed_out is not None:
            self.result = _opponent(self.timed_out)
        # Forbidden cells: no need to compute them for the AI.
        if self.result is not None or self.is_ai_turn():
            self.forbidden = []
        else:
            self.forbidden = compute_forbidden(self.board)

    def request_hint(
            self
    ) -> None:
        """Ask for a move suggestion (computed after the next display, like
        the AI's move). No effect if the game is over or if it is the AI's
        turn."""

        if self.result is None and not self.is_ai_turn():
            self.hint_requested = True

    def compute_hint(
            self
    ) -> None:
        """Search the best move of the current player (depth HINT_DEPTH) and
        note how long it took. The weights of the profile are those of the AI's
        opponent (the human): here the player who searches is the human, so we
        go back to the base weights."""

        self.searcher.reset_opponent_weights()
        start = time.perf_counter()
        cell = self.board.best_move(self.searcher, HINT_DEPTH)
        self.hint_time = time.perf_counter() - start
        self.hint = None if cell is None else (cell.row, cell.column)
        self.hint_requested = False

    def play_ai_turn(
            self
    ) -> None:

        if self.ai_player is None:
            raise RuntimeError("no AI plays in this game")

        self.hint = None
        if self.profile is not None:
            # Before the timer : computing the weights is not search time.
            self.searcher.set_opponent_weights(self.profile.weights())
            # "move" : the number of the AI move that is about to be played.
            self.profile_log.append(
                {"move": len(self.board.history) + 1, **self.profile.summary()}
            )
            if SHOW_PROFILE:
                print(self.profile.describe(), flush=True)
        start = time.perf_counter()
        cell = self.board.best_move(self.searcher, self.depth)
        self.ai_times.append(time.perf_counter() - start)
        if cell is None:
            # No legal move although the game is not over: end it rather
            # than loop forever.
            self.result = "draw"
        else:
            self.board.play(cell)
            self.result = compute_result(self.board)
        self.forbidden = (
            []
            if self.result is not None
            else compute_forbidden(self.board)
        )
