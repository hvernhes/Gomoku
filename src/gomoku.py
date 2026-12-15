import pygame
import sys
from board_constants import WHITE
from src.game.GameState import GameState
from src.helpers.config import load_config
from src.helpers.events import (
    process_events,
    process_menu_events
)
from src.helpers.initialisation import initialize_display
from src.ui.menu import (
    ACTION_MENU,
    ACTION_PLAY,
    ACTION_QUIT,
    MenuSettings,
    build_menu_layout,
    draw_menu
)
from src.ui.window import draw_all_window
from window_constants import FPS


USAGE = "usage: python3 -m src.gomoku [--hotseat]"


def main(
        ai_player: int | None = WHITE,
        show_menu: bool = True
):
    """Lance le jeu. Avec le menu (par defaut), le joueur choisit le mode, sa
    couleur et le niveau de l'IA. Sans menu, la partie demarre tout de suite :
    ai_player = couleur jouee par l'IA, ou None pour un hotseat (deux
    humains), a la profondeur de gomoku.conf."""

    # The settings come first: an invalid gomoku.conf must stop the program
    # with a clear message, before any window is opened.
    try:
        config = load_config()
    except (ValueError, RuntimeError) as error:
        print(error, file=sys.stderr)
        return 2

    pygame.init()
    state = None

    try:
        screen, fonts, ghosts, clock, layout = initialize_display()
        menu_layout = build_menu_layout()
        # The depth of gomoku.conf is the level preselected on the menu.
        settings = MenuSettings.from_depth(config.depth)
        if not show_menu:
            state = GameState.new(ai_player, config)

        running = True
        while running:
            if state is None:
                action = process_menu_events(settings, menu_layout)
                if action == ACTION_QUIT:
                    break
                draw_menu(screen, fonts, menu_layout, settings)
                pygame.display.flip()
                if action == ACTION_PLAY:
                    # The level only sets the depth: the other settings of
                    # gomoku.conf are those of every level.
                    config.depth = settings.depth
                    state = GameState.new(
                        settings.ai_player,
                        config,
                        settings.opening_rule,
                        settings.blitz
                    )
                clock.tick(FPS)
                continue

            action = process_events(state, layout)
            if action == ACTION_QUIT:
                break
            if action == ACTION_MENU:
                # The game is kept in its log; the menu remembers the choices.
                state.save_log()
                state = None
                continue

            # Blitz: a new turn restarts the clock, a late one loses. Before
            # ai_turn: a game lost on time is over, the AI must not play.
            state.update_clock()

            ai_turn = state.is_ai_turn()
            thinking = ai_turn or state.hint_requested

            draw_all_window(
                screen,
                state.board,
                fonts,
                state.result,
                state.forbidden,
                ghosts,
                layout,
                state.ai_player,
                state.ai_times,
                thinking,
                state.depth,
                state.hint,
                state.hint_time,
                state.time_left()
            )

            pygame.display.flip()

            # Le tour de l'IA (et la suggestion de coup) viennent apres
            # l'affichage : la pierre de l'humain et "AI thinking..." sont
            # deja a l'ecran quand la fenetre se fige.
            if ai_turn:
                state.play_ai_turn()
            elif state.hint_requested:
                state.compute_hint()

            clock.tick(FPS)

    finally:
        # Le journal est sauvegarde aussi si le programme plante.
        if state is not None:
            state.save_log()
        pygame.quit()


if __name__ == "__main__":

    arguments = sys.argv[1:]
    if arguments == ["--hotseat"]:
        sys.exit(main(ai_player=None, show_menu=False))
    if arguments:
        print(USAGE)
        sys.exit(2)

    sys.exit(main())
