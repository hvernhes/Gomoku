"""Opening positions of the start rules: Pro, Swap and Swap2.

An opening is a few moves, written in the format of the game logs
(openings/<rule>/<rule>_N.log), that are played on the board before the game
starts. After the opening it is White's turn. The openings of a rule are
balanced, so that the side that has to play is not at a disadvantage whatever
the colour of the human.

Standard is the game without opening: the board starts empty.
"""
import os
import random
import re
from dataclasses import dataclass

# Rules of the menu, in the order of its buttons.
RULES = ("Standard", "Pro", "Swap", "Swap2")
STANDARD = RULES[0]

# openings/ at the root of the repository (like logs/ and gomoku.conf).
OPENINGS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__)
    ))),
    "openings"
)

MOVE_LINE = re.compile(r"^\d+\s+(?:Black|White)\s+\((\d+), (\d+)\)")


@dataclass(frozen=True)
class Opening:
    rule: str                        # "Pro", "Swap" or "Swap2"
    name: str                        # name of the file, "pro_3"
    moves: tuple[tuple[int, int], ...]

    @property
    def label(self) -> str:
        """For the game log: "pro (pro_3)"."""

        return f"{self.rule.lower()} ({self.name})"


def read_opening(
        rule: str,
        path: str
) -> Opening | None:
    """The opening of a file, or None if it cannot be read or has no move: a
    broken file must never stop the game."""

    try:
        with open(path, encoding="utf-8") as opening_file:
            moves = tuple(
                (int(match.group(1)), int(match.group(2)))
                for match in map(MOVE_LINE.match, opening_file)
                if match
            )
    except (OSError, ValueError):
        return None
    if not moves:
        return None

    return Opening(rule, os.path.splitext(os.path.basename(path))[0], moves)


def list_openings(
        rule: str,
        directory: str = OPENINGS_DIR
) -> list[Opening]:
    """The openings of a rule, by file name (empty for Standard, for a rule
    without files or when the folder is missing)."""

    if rule == STANDARD:
        return []
    folder = os.path.join(directory, rule.lower())
    try:
        names = sorted(os.listdir(folder))
    except OSError:
        return []

    openings = []
    for name in names:
        if name.endswith(".log"):
            opening = read_opening(rule, os.path.join(folder, name))
            if opening is not None:
                openings.append(opening)

    return openings


def pick_opening(
        rule: str,
        generator: random.Random | None = None,
        directory: str = OPENINGS_DIR
) -> Opening | None:
    """One opening of the rule, drawn at random; None for Standard or when the
    rule has no usable file (the game then starts on an empty board)."""

    openings = list_openings(rule, directory)
    if not openings:
        return None

    return (generator or random).choice(openings)
