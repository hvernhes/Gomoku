from board import (
    BOARD_COLOR,
    NUMBER_OF_CELLS,
    STONE_RADIUS
)


WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 960

WINDOW_TITLE = "GOMOKU"

CELL_SIZE = 48
BOARD_MARGIN = 40
PLAYGROUND_SIZE = ((NUMBER_OF_CELLS - 1) * CELL_SIZE) + (BOARD_MARGIN * 2)
PANEL_WIDTH = WINDOW_WIDTH - PLAYGROUND_SIZE
PANEL_HEIGHT = PLAYGROUND_SIZE
PANEL_MARGIN = 30

FORBIDDEN_RADIUS = 8

PLAYGROUND_COLOR = BOARD_COLOR
FORBIDDEN_COLOR = (200, 30, 30)
HINT_COLOR = (60, 180, 75)      # pierre fantome de la suggestion de coup
LAST_MOVE_COLOR = (220, 40, 40)     # point sur la derniere pierre posee
LAST_MOVE_RADIUS = 6
WINNING_COLOR = (255, 30, 30)       # anneau autour des pierres alignees gagnantes
WINNING_WIDTH = 4
DIM_COLOR = (110, 110, 110, 90)     # voile gris leger sur le plateau en fin de partie
GHOST_ALPHA = 110    # transparence de l'apercu (0 = invisible, 255 = opaque)

CLOCK_LOW_COLOR = (255, 80, 80)     # blitz countdown when little time is left
CLOCK_LOW_SECONDS = 5

PANEL_COLOR = (45, 45, 48)
BUTTON_COLOR = (90, 90, 96)
TEXT_COLOR = (240, 240, 240)

SNAP_DISTANCE = STONE_RADIUS

# Menu screen
SELECTED_COLOR = (190, 140, 70)
HOVER_COLOR = (120, 120, 128)
DISABLED_COLOR = (62, 62, 66)
DISABLED_TEXT_COLOR = (120, 120, 125)

MENU_TITLE_Y = 150
MENU_LABEL_X = 248          # left column: row labels
MENU_BUTTONS_X = 388        # right column: the buttons of each row
MENU_BUTTONS_WIDTH = 645    # every row spans the same width
MENU_BUTTON_HEIGHT = 56
MENU_BUTTON_GAP = 15
MENU_MODE_Y = 290
MENU_COLOR_Y = 390
MENU_LEVEL_Y = 490
MENU_OPENING_Y = 600
MENU_CLOCK_Y = 690
MENU_PLAY_Y = 780
MENU_QUIT_Y = 860

BIG_FONT = 64
NORMAL_FONT = 30
SMALL_FONT = 22

FPS = 60
