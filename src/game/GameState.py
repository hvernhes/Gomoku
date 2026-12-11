import time
from dataclasses import dataclass
import ai_engine
from src.game.Board import Board
from src.helpers.computation import (
    compute_forbidden,
    compute_result
)
from src.helpers.config import load_config
from src.helpers.game_log import (
    new_log_path,
    save_game_log
)
from src.helpers.initialisation import iniatilze_game
from src.helpers.ui import LEVELS

# The suggestion always uses the strongest level, whatever the level of the AI.
HINT_DEPTH = LEVELS[-1][1]


@dataclass
class GameState:
    board: Board
    result: str | int | None
    forbidden: list[tuple[int, int]]
    ai_times: list[float]   # duree de reflexion de l'IA a chaque coup (s)
    log_path: str
    ai_player: int | None   # couleur de l'IA, None en hotseat
    depth: int              # profondeur de recherche de l'IA (journalisee)
    searcher: ai_engine.Searcher   # recherche C++ (IA et suggestion de coup)
    # Suggestion de coup : la case conseillee tant que le plateau n'a pas
    # change, le temps de la derniere suggestion, et la demande en attente.
    hint: tuple[int, int] | None = None
    hint_time: float | None = None
    hint_requested: bool = False

    @classmethod
    def new(
            cls,
            ai_player: int | None,
            config: ai_engine.Config | None = None
    ) -> "GameState":
        """New game. `config`: the settings (depth, radius of the candidate
        cells, top-K, heuristic weights); by default the ones of gomoku.conf."""

        if config is None:
            config = load_config()
        board, result, forbidden = iniatilze_game()
        # The search lives in C++ (same algorithm as src/ai/minimax.py). One
        # searcher for the whole game: it keeps nothing between two searches.
        # Also in hotseat: it gives the move suggestions.
        searcher = ai_engine.Searcher(
            config.weights,
            config.candidate_radius,
            top_k=ai_engine.TopK(
                config.top_k_start,
                config.top_k_step,
                config.top_k_floor
            )
        )

        return cls(
            board,
            result,
            forbidden,
            [],
            new_log_path(),
            ai_player,
            config.depth,
            searcher
        )

    def is_ai_turn(
            self
    ) -> bool:
        """C'est a l'IA de jouer : partie en cours et main a la couleur de
        l'IA (jamais en hotseat, ai_player vaut alors None)."""

        return (
            self.ai_player is not None
            and self.result is None
            and self.board.current_player == self.ai_player
        )

    def undo_for_human(
            self
    ) -> None:
        """Annule le dernier coup ; si la main revient a l'IA, annule aussi
        son coup, pour que ce soit a l'humain de jouer (sinon l'IA rejouerait
        aussitot la meme chose). Le temps de reflexion d'un coup de l'IA
        annule est retire aussi : le compteur « Moves », le dernier temps, la
        moyenne et le journal ne comptent que les coups encore sur le
        plateau."""

        self._undo_one()
        if (
            self.ai_player is not None
            and self.board.current_player == self.ai_player
            and self.board.history
        ):
            self._undo_one()

    def _undo_one(
            self
    ) -> None:
        """Annule un coup. Apres l'annulation la main revient a la couleur qui
        avait joue ce coup : si c'est celle de l'IA, c'etait un coup de l'IA
        et son temps part avec lui."""

        self.board.undo()
        if (
            self.ai_player is not None
            and self.board.current_player == self.ai_player
            and self.ai_times
        ):
            self.ai_times.pop()

    def save_log(
            self
    ) -> None:

        save_game_log(
            self.log_path,
            self.board,
            self.ai_player,
            self.ai_times,
            self.depth
        )

    def restart(
            self
    ) -> None:
        """La partie finie est sauvegardee avant d'etre remplacee."""

        self.save_log()
        self.board = Board()
        self.ai_times = []
        self.hint = None
        self.hint_time = None
        self.hint_requested = False
        self.log_path = new_log_path()

    def refresh(
            self
    ) -> None:
        """Recalcule le resultat et les cases interdites apres un
        changement."""

        # The position changed: the suggestion no longer applies.
        self.hint = None
        self.result = compute_result(self.board)
        # Cases interdites : inutile de les calculer pour l'IA.
        if self.result is not None or self.is_ai_turn():
            self.forbidden = []
        else:
            self.forbidden = compute_forbidden(self.board)

    def request_hint(
            self
    ) -> None:
        """Demande une suggestion de coup (calculee apres le prochain
        affichage, comme le coup de l'IA). Sans effet si la partie est
        finie ou si c'est a l'IA de jouer."""

        if self.result is None and not self.is_ai_turn():
            self.hint_requested = True

    def compute_hint(
            self
    ) -> None:
        """Cherche le meilleur coup du joueur courant (profondeur HINT_DEPTH)
        et note le temps que ca a pris."""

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
        start = time.perf_counter()
        cell = self.board.best_move(self.searcher, self.depth)
        self.ai_times.append(time.perf_counter() - start)
        if cell is None:
            # Aucun coup legal alors que la partie n'est pas finie :
            # on la termine plutot que de reboucler.
            self.result = "draw"
        else:
            self.board.play(cell)
            self.result = compute_result(self.board)
        self.forbidden = (
            []
            if self.result is not None
            else compute_forbidden(self.board)
        )
