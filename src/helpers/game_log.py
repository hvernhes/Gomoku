"""Journal d'une partie, ecrit en une fois a partir de board.history.

Sert a etudier une partie apres coup. Une erreur d'ecriture est ignoree : le
jeu ne doit jamais planter a cause du journal.
"""
import os
from datetime import datetime

from board_constants import (
    BLACK,
    WHITE
)
from src.game.Board import Board
from src.helpers.computation import compute_result
from src.helpers.utils import opponent_of

PLAYER_NAMES = {BLACK: "Black", WHITE: "White"}

# Dossier logs/ a la racine du depot (ignore par git).
LOG_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__)
    ))),
    "logs"
)


def new_log_path(
        directory: str = LOG_DIR
) -> str:
    """Chemin du fichier de la partie qui commence."""

    stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    return os.path.join(directory, f"game_{stamp}.log")


def save_game_log(
        path: str,
        board: Board,
        ai_player: int | None,
        ai_times: list[float],
        depth: int | None = None,
        profile_log: list[dict] | None = None,
        opening: str | None = None,
        blitz_seconds: float | None = None,
        timed_out: int | None = None
) -> None:
    """Ecrit la partie telle qu'elle est (le fichier est ecrase) : coups,
    captures, resultat s'il y en a un, plateau final, temps de l'IA et, s'il y
    en a un, le profil de l'adversaire avant chaque coup de l'IA. `opening`
    (ex. "pro (pro_3)") est ecrit dans l'en-tete ; les coups de l'ouverture
    sont les premiers coups de la liste. En blitz, `blitz_seconds` (la limite
    par coup) est ecrit dans l'en-tete, et `timed_out` (la couleur qui a
    depasse le temps) donne le resultat quand le plateau n'a pas de vainqueur.
    Ne fait rien si aucun coup n'a ete joue."""

    if not board.history:
        return

    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as log_file:
            log_file.write(
                _format_game(
                    board, ai_player, ai_times, depth, profile_log, opening,
                    blitz_seconds, timed_out
                )
            )
    except OSError:
        pass


def _format_game(
        board: Board,
        ai_player: int | None,
        ai_times: list[float],
        depth: int | None,
        profile_log: list[dict] | None = None,
        opening: str | None = None,
        blitz_seconds: float | None = None,
        timed_out: int | None = None
) -> str:

    if ai_player is None:
        mode = "hotseat"
    else:
        mode = f"human vs AI, AI plays {PLAYER_NAMES[ai_player]}"
        if depth is not None:
            mode += f", depth {depth}"
    if opening:
        mode += f", opening: {opening}"
    if blitz_seconds is not None:
        mode += f", blitz {blitz_seconds:g} s"

    lines = [
        f"Game log - saved {datetime.now():%Y-%m-%d %H:%M:%S}"
        f" - mode: {mode}",
        "Coordinates are (row, col), from 0 to 18.",
        ""
    ]

    # history ne garde pas le joueur de chaque coup, et une pierre capturee
    # n'est plus sur la grille : on remonte l'alternance depuis le dernier
    # joueur (celui qui n'a pas la main).
    total = len(board.history)
    last_mover = opponent_of(board.current_player)
    captured_by = {BLACK: 0, WHITE: 0}
    for number, (row, col, captured) in enumerate(board.history, start=1):
        if (total - number) % 2 == 0:
            player = last_mover
        else:
            player = opponent_of(last_mover)
        name = PLAYER_NAMES[player]
        line = f"{number:<4}{name:<7}({row}, {col})"
        if captured:
            captured_by[player] += len(captured)
            # Tri : l'ordre de board.history depend de la direction de la
            # capture, le journal doit etre lisible et previsible.
            pairs = " ".join(
                f"({cell.row}, {cell.column})"
                for cell in sorted(
                    captured,
                    key=lambda cell: (cell.row, cell.column)
                )
            )
            line += f"  captured {pairs}  [{name}: {captured_by[player]}]"
        lines.append(line)

    lines.append("")
    result = compute_result(board)
    if result is None and timed_out is not None:
        lines.append(
            f"Result: {PLAYER_NAMES[opponent_of(timed_out)]} wins on time"
            f" ({PLAYER_NAMES[timed_out]} ran out of time)"
        )
    elif result is None:
        lines.append("Result: game not finished")
    elif result == "draw":
        lines.append("Result: Draw")
    else:
        lines.append(f"Result: {PLAYER_NAMES[result]} wins")
    lines.append(
        f"Captures: Black {board.captures[BLACK]},"
        f" White {board.captures[WHITE]}"
    )
    if ai_times:
        # Apres un Undo, la liste peut contenir le temps d'un coup annule.
        lines.append(
            "AI times (s): "
            + ", ".join(f"{t:.2f}" for t in ai_times)
            + f"  ({len(ai_times)} moves,"
            f" average {sum(ai_times) / len(ai_times):.2f},"
            f" max {max(ai_times):.2f})"
        )
    if profile_log:
        # No line of this section starts with a move number and a colour:
        # the tools that read the logs only look at those lines.
        lines.append(
            "Opponent profile before each AI move"
            " (captures taken / opportunities of the window):"
        )
        for entry in profile_log:
            lines.append(
                f"  move {entry['move']}:"
                f" {entry['taken']}/{entry['opportunities']},"
                f" rate {entry['rate']:.2f},"
                f" factor {entry['factor']:.2f},"
                f" stone_capture {entry['stone_capture']}"
            )
    lines.append("")
    lines.append("Final board (X = Black, O = White):")
    lines.append(str(board))

    return "\n".join(lines) + "\n"
