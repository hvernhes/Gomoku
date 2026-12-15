from dataclasses import dataclass
import pygame
from board_constants import BLACK, WHITE
from src.helpers.openings import RULES
from src.helpers.ui_helpers import BLITZ_SECONDS, LEVELS
from window_constants import (
    DISABLED_COLOR,
    DISABLED_TEXT_COLOR,
    HOVER_COLOR,
    BUTTON_COLOR,
    MENU_BUTTON_GAP,
    MENU_BUTTON_HEIGHT,
    MENU_BUTTONS_WIDTH,
    MENU_BUTTONS_X,
    MENU_CLOCK_Y,
    MENU_COLOR_Y,
    MENU_LABEL_X,
    MENU_LEVEL_Y,
    MENU_MODE_Y,
    MENU_OPENING_Y,
    MENU_PLAY_Y,
    MENU_QUIT_Y,
    MENU_TITLE_Y,
    PANEL_COLOR,
    SELECTED_COLOR,
    TEXT_COLOR,
    WINDOW_WIDTH
)


ACTION_PLAY = "play"
ACTION_QUIT = "quit"
ACTION_MENU = "menu"        # back to the menu from a game

# Level preselected when gomoku.conf has a depth that is not one of the levels.
FALLBACK_LEVEL = 2          # Hard


@dataclass
class MenuSettings:
    """What the player has chosen on the menu screen."""

    vs_ai: bool = True
    human_color: int = BLACK
    level: int = FALLBACK_LEVEL     # index in LEVELS
    opening: int = 0                # index in RULES (0 = Standard)
    blitz: bool = False             # clock: a move must be played in time

    @classmethod
    def from_depth(cls, depth: int) -> "MenuSettings":
        """Settings with the level whose depth is `depth` preselected (the
        fallback level if there is none)."""

        for index, (_, level_depth) in enumerate(LEVELS):
            if level_depth == depth:
                return cls(level=index)

        return cls()

    @property
    def ai_player(self) -> int | None:
        """Colour played by the AI; None in hotseat."""

        if not self.vs_ai:
            return None

        return WHITE if self.human_color == BLACK else BLACK

    @property
    def depth(self) -> int:
        return LEVELS[self.level][1]

    @property
    def opening_rule(self) -> str:
        """Start rule chosen: Standard, Pro, Swap or Swap2."""

        return RULES[self.opening]


@dataclass
class MenuLayout:
    mode_buttons: list[pygame.Rect]     # [vs AI, hotseat]
    color_buttons: list[pygame.Rect]    # [Black, White]
    level_buttons: list[pygame.Rect]    # one per level, in the order of LEVELS
    opening_buttons: list[pygame.Rect]  # one per rule, in the order of RULES
    clock_buttons: list[pygame.Rect]    # [Standard, Blitz]
    play_button: pygame.Rect
    quit_button: pygame.Rect


def _split_row(
        y: int,
        count: int
) -> list[pygame.Rect]:
    """`count` buttons side by side, filling the width of a row."""

    width = (
        MENU_BUTTONS_WIDTH - MENU_BUTTON_GAP * (count - 1)
    ) // count

    return [
        pygame.Rect(
            MENU_BUTTONS_X + i * (width + MENU_BUTTON_GAP),
            y,
            width,
            MENU_BUTTON_HEIGHT
        )
        for i in range(count)
    ]


def build_menu_layout() -> MenuLayout:

    return MenuLayout(
        _split_row(MENU_MODE_Y, 2),
        _split_row(MENU_COLOR_Y, 2),
        _split_row(MENU_LEVEL_Y, len(LEVELS)),
        _split_row(MENU_OPENING_Y, len(RULES)),
        _split_row(MENU_CLOCK_Y, 2),
        pygame.Rect(
            MENU_BUTTONS_X, MENU_PLAY_Y, MENU_BUTTONS_WIDTH, 64
        ),
        pygame.Rect(
            MENU_BUTTONS_X, MENU_QUIT_Y, MENU_BUTTONS_WIDTH, 48
        )
    )


def handle_menu_click(
        pos: tuple[int, int],
        layout: MenuLayout,
        settings: MenuSettings
) -> str | None:
    """Applies a click: changes the settings, or returns ACTION_PLAY /
    ACTION_QUIT. The colour and level rows do nothing in hotseat."""

    if layout.play_button.collidepoint(pos):
        return ACTION_PLAY
    if layout.quit_button.collidepoint(pos):
        return ACTION_QUIT

    for i, button in enumerate(layout.mode_buttons):
        if button.collidepoint(pos):
            settings.vs_ai = (i == 0)

    # The start rule applies to both modes (an opening also fits a hotseat).
    for i, button in enumerate(layout.opening_buttons):
        if button.collidepoint(pos):
            settings.opening = i

    # The clock applies to both modes: the AI is timed like a human.
    for i, button in enumerate(layout.clock_buttons):
        if button.collidepoint(pos):
            settings.blitz = (i == 1)

    if settings.vs_ai:
        for color, button in zip(
            (BLACK, WHITE), layout.color_buttons
        ):
            if button.collidepoint(pos):
                settings.human_color = color
        for i, button in enumerate(layout.level_buttons):
            if button.collidepoint(pos):
                settings.level = i

    return None


def _draw_choice(
        screen: pygame.Surface,
        font: pygame.font.Font,
        rectangle: pygame.Rect,
        text: str,
        selected: bool,
        enabled: bool
) -> None:

    if not enabled:
        color, text_color = DISABLED_COLOR, DISABLED_TEXT_COLOR
    elif selected:
        color, text_color = SELECTED_COLOR, TEXT_COLOR
    elif rectangle.collidepoint(pygame.mouse.get_pos()):
        color, text_color = HOVER_COLOR, TEXT_COLOR
    else:
        color, text_color = BUTTON_COLOR, TEXT_COLOR

    pygame.draw.rect(screen, color, rectangle, border_radius=8)
    label = font.render(text, True, text_color)
    screen.blit(label, label.get_rect(center=rectangle.center))


def _draw_row(
        screen: pygame.Surface,
        fonts: dict[str, pygame.font.Font],
        title: str,
        buttons: list[pygame.Rect],
        texts: list[str],
        selected: int,
        enabled: bool
) -> None:

    label = fonts["normal"].render(
        title,
        True,
        TEXT_COLOR if enabled else DISABLED_TEXT_COLOR
    )
    screen.blit(
        label,
        label.get_rect(midleft=(MENU_LABEL_X, buttons[0].centery))
    )
    for i, (button, text) in enumerate(zip(buttons, texts)):
        _draw_choice(
            screen, fonts["normal"], button, text, i == selected, enabled
        )


def draw_menu(
        screen: pygame.Surface,
        fonts: dict[str, pygame.font.Font],
        layout: MenuLayout,
        settings: MenuSettings
) -> None:

    screen.fill(PANEL_COLOR)

    title = fonts["big"].render("GOMOKU", True, TEXT_COLOR)
    screen.blit(
        title, title.get_rect(center=(WINDOW_WIDTH // 2, MENU_TITLE_Y))
    )

    _draw_row(
        screen, fonts, "Mode", layout.mode_buttons,
        ["vs AI", "Hotseat"], 0 if settings.vs_ai else 1, True
    )
    _draw_row(
        screen, fonts, "You play", layout.color_buttons,
        ["Black (first)", "White"],
        0 if settings.human_color == BLACK else 1, settings.vs_ai
    )
    _draw_row(
        screen, fonts, "Level", layout.level_buttons,
        [name for name, _ in LEVELS], settings.level, settings.vs_ai
    )
    if settings.vs_ai:
        depth = fonts["small"].render(
            f"Depth {settings.depth}", True, TEXT_COLOR
        )
        screen.blit(
            depth,
            (
                MENU_BUTTONS_X,
                MENU_LEVEL_Y + MENU_BUTTON_HEIGHT + MENU_BUTTON_GAP
            )
        )

    _draw_row(
        screen, fonts, "Opening", layout.opening_buttons,
        list(RULES), settings.opening, True
    )
    _draw_row(
        screen, fonts, "Clock", layout.clock_buttons,
        ["Standard", f"Blitz ({BLITZ_SECONDS} s)"],
        1 if settings.blitz else 0, True
    )

    _draw_choice(
        screen, fonts["big"], layout.play_button, "Play", True, True
    )
    _draw_choice(
        screen, fonts["normal"], layout.quit_button, "Quit", False, True
    )
