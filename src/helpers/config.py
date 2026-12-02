"""Loading of the settings file (gomoku.conf, at the root of the repository).

The file is read and checked by the C++ core (ai_engine.load_config): the
depth and the radius of the candidate cells are used there. Python only asks
for the result.
"""
import os
import sys

import ai_engine

CONFIG_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "gomoku.conf"
)


def load_config(
        path: str = CONFIG_PATH
) -> ai_engine.Config:
    """The settings of the game. A missing file gives the default settings
    (with a message on the error output); an invalid file raises ValueError,
    whose message gives the file, the line and the reason."""

    if not os.path.exists(path):
        print(f"{path} not found: default settings", file=sys.stderr)
        return ai_engine.default_config()

    return ai_engine.load_config(path)
