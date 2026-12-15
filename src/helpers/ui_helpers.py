from board_constants import (
    BLACK_STONE_COLOR,
    WHITE_STONE_COLOR
)
from board_constants import BLACK


# Difficulty levels: (name, search depth). Only the depth changes from one level
# to the next. The depths are even: with an odd depth the evaluation does not
# know who is to play and underestimates the opponent's threats.
LEVELS = (
    ("Easy", 1),
    ("Medium", 2),
    ("Hard", 6),
    ("Hardcore", 10),
)

# Blitz clock: every move must be played within this time (in seconds), or the
# player who has to move loses.
BLITZ_SECONDS = 15


def get_level_name(
        depth: int
) -> str:
    """Name of the level that has this depth ("Custom" for any other depth,
    for example one set by hand in gomoku.conf)."""

    for name, level_depth in LEVELS:
        if level_depth == depth:
            return name

    return "Custom"


def get_player_name(
        player: int
) -> str:

    return "Black" if player == BLACK else "White"


def get_stone_color(
        player: int
) -> tuple[int, int, int]:

    return BLACK_STONE_COLOR if player == BLACK else WHITE_STONE_COLOR
