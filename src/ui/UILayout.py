from dataclasses import dataclass
import pygame


@dataclass
class UILayout:

    undo_panel_button: pygame.Rect
    panel_menu_button: pygame.Rect
    # "Hint" during the game, "Restart" once it is over.
    action_panel_button: pygame.Rect
