
import random
import sys
import os
import math

# =====================================================
# SITOTA HUB - SNAKE GAME PRO MAX
# =====================================================

pygame.init()

WIDTH, HEIGHT = 800, 620
CELL = 20
BOARD_Y = 80
BOARD_H = HEIGHT - BOARD_Y

COLS = WIDTH // CELL
ROWS = BOARD_H // CELL

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("SITOTA HUB | Snake Game PRO MAX")

clock = pygame.time.Clock()

# COLORS
DARK = (15, 10, 30)
PANEL = (27, 18, 48)
PURPLE = (145, 70, 255)
LIGHT_PURPLE = (195, 145, 255)
WHITE = (245, 240, 255)
GREEN = (70, 240, 145)
RED = (255, 75, 110)
YELLOW = (255, 220, 90)

# FONTS
font = pygame.font.SysFont("arial", 22, bold=True)
small = pygame.font.SysFont("arial", 16)
medium = pygame.font.SysFont("arial", 30, bold=True)
big = pygame.font.SysFont("arial", 55, bold=True)

# GAME SETTINGS
FPS = 60
game_speed = 9
auto_speed = False

# STATES
MENU = "menu"
PLAYING = "playing"
PAUSED = "paused"
GAME_OVER = "game_over"

state = MENU

# GAME VARIABLES
snake = []
previous_snake = []
food = None

direction = (1, 0)
next_direction = (1, 0)

score = 0
high_score = 0

move_timer = 0
food_pulse = 0

sound_on = True
music_on = False

particles = []
background_particles = []

# =====================================================
# HIGH SCORE
# =====================================================

SAVE_FILE = "snake_highscore.txt"

if os.path.exists(SAVE_FILE):
    try:
        with open(SAVE_FILE, "r") as file:
            high_score = int(file.read())
    except:
        high_score = 0


def save_high_score():
    try:
        with open(SAVE_FILE, "w") as file:
            file.write(str(high_score))
    except:
        pass


# =====================================================
# SOUND
# =====================================================

eat_sound = None
game
