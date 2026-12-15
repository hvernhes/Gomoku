import pygame
from src.game.Cell import Cell
from src.game.GameState import GameState
from src.helpers.computation import pixel_to_intersection
from src.ui.menu import (
    ACTION_MENU,
    ACTION_PLAY,
    ACTION_QUIT,
    MenuLayout,
    MenuSettings,
    handle_menu_click
)
from src.ui.UILayout import UILayout


def handle_click(
        pos,
        state: GameState,
        layout: UILayout
) -> bool:

    changed = False

    if state.is_ai_turn():
        return changed

    # The same button asks for a hint during the game and restarts it at the
    # end; Undo works in both cases.
    if layout.action_panel_button.collidepoint(pos):
        if state.result is None:
            state.request_hint()
        else:
            state.restart()
            changed = True
        return changed

    if layout.undo_panel_button.collidepoint(pos):
        if state.can_undo():
            state.undo_for_human()
            changed = True
        return changed

    if state.result is None:
        cell = pixel_to_intersection(*pos)

        if cell is not None:
            cell = Cell(*cell)

            if state.board.is_legal(cell):
                state.play_human(cell)

                changed = True

    return changed


def wants_menu(
        pos,
        state: GameState,
        layout: UILayout
) -> bool:
    """Click on the Menu button of the panel (during the game and after the
    end)."""

    return layout.panel_menu_button.collidepoint(pos)


def process_events(
        state: GameState,
        layout: UILayout
) -> str | None:
    """Read the events. Returns ACTION_QUIT when the window is closed,
    ACTION_MENU when the player asks for the menu, None otherwise."""

    action = None
    changed = False

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            action = ACTION_QUIT

        elif (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
        ):
            if wants_menu(event.pos, state, layout):
                # The rest of the events belong to the game we leave.
                action = action or ACTION_MENU
                break
            if handle_click(event.pos, state, layout):
                changed = True

    if changed:
        state.refresh()

    return action


def process_menu_events(
        settings: MenuSettings,
        layout: MenuLayout
) -> str | None:
    """Reads the events of the menu screen. Applies the clicks to `settings`
    and returns ACTION_PLAY or ACTION_QUIT when the player chose one (closing
    the window and Escape quit, Enter plays), None otherwise."""

    action = None

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            action = ACTION_QUIT

        elif (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
        ):
            action = handle_menu_click(event.pos, layout, settings) or action

        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                action = ACTION_PLAY
            elif event.key == pygame.K_ESCAPE:
                action = ACTION_QUIT

    return action
