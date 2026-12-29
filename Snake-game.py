
import pygame
import random
import sys
import os
import math
import array
import json

# ============================================================
# SITOTA HUB - SNAKE GAME ULTIMATE
# Created by Sitota Hub
# ============================================================

pygame.init()

# SOUND SYSTEM
SOUND_AVAILABLE = True
try:
    pygame.mixer.init()
except pygame.error:
    SOUND_AVAILABLE = False

# ============================================================
# SCREEN SETTINGS
# ============================================================

WIDTH = 800
HEIGHT = 620
CELL = 20

BOARD_Y = 100
BOARD_H = 500

COLS = WIDTH // CELL
ROWS = BOARD_H // CELL

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("SITOTA HUB | SNAKE GAME ULTIMATE")

clock = pygame.time.Clock()

# ============================================================
# COLORS
# ============================================================

PURPLE = (145, 70, 255)
LIGHT_PURPLE = (190, 140, 255)
DARK_PURPLE = (55, 20, 100)

DARK = (12, 8, 25)
BACKGROUND = (17, 10, 32)

WHITE = (255, 255, 255)
GREEN = (70, 255, 140)
RED = (255, 65, 100)
YELLOW = (255, 220, 80)
BLUE = (70, 180, 255)

# ============================================================
# FONTS
# ============================================================

FONT_SMALL = pygame.font.SysFont("arial", 17)
FONT_MEDIUM = pygame.font.SysFont("arial", 23, bold=True)
FONT_BIG = pygame.font.SysFont("arial", 43, bold=True)
FONT_TITLE = pygame.font.SysFont("arial", 55, bold=True)

# ============================================================
# GAME SETTINGS
# ============================================================

FPS = 60

BASE_SPEED = 8
AUTO_SPEED = False

SOUND_ON = True
MUSIC_ON = False

STATE = "MENU"

score = 0
level = 1
high_score = 0

snake = []
direction = (1, 0)
next_direction = (1, 0)

food = (15, 12)

move_timer = 0
move_delay = 130

particles = []

# ============================================================
# HIGH SCORE SAVE SYSTEM
# ============================================================

SAVE_FILE = "snake_highscore.json"


def load_high_score():
    global high_score

    try:
        if os.path.exists(SAVE_FILE):
            with open(SAVE_FILE, "r") as file:
                data = json.load(file)
                high_score = data.get("high_score", 0)

    except (OSError, ValueError, TypeError):
        high_score = 0


def save_high_score():
    try:
        with open(SAVE_FILE, "w") as file:
            json.dump({"high_score": high_score}, file)

    except OSError:
        pass


load_high_score()

# ============================================================
# SOUND EFFECTS
# ============================================================

def create_sound(frequency, duration=0.12, volume=0.3):
    if not SOUND_AVAILABLE:
        return None

    try:
        sample_rate = 22050
        samples = int(sample_rate * duration)

        buffer = array.array("h")

        for i in range(samples):
            t = i / sample_rate

            wave = math.sin(
                2 * math.pi * frequency * t
            )

            fade = min(1, i / 300, (samples - i) / 300)

            value = int(
                32767 * volume * wave * fade
            )

            buffer.append(value)

        return pygame.mixer.Sound(buffer=buffer.tobytes())

    except (pygame.error, ValueError):
        return None


eat_sound = create_sound(850, 0.12, 0.4)
level_sound = create_sound(1100, 0.2, 0.4)
gameover_sound = create_sound(180, 0.35, 0.4)
click_sound = create_sound(550, 0.08, 0.25)


def play_sound(sound):
    if SOUND_ON and sound:
        sound.play()


# ============================================================
# BACKGROUND STARS
# ============================================================

stars = []

for i in range(90):
    stars.append({
        "x": random.randint(0, WIDTH),
        "y": random.randint(0, HEIGHT),
        "size": random.randint(1, 3),
        "speed": random.uniform(10, 35),
        "alpha": random.randint(80, 220)
    })


def draw_background(dt):
    screen.fill(BACKGROUND)

    for star in stars:
        star["y"] += star["speed"] * dt

        if star["y"] > HEIGHT:
            star["y"] = 0
            star["x"] = random.randint(0, WIDTH)

        color = (
            min(255, star["alpha"]),
            100,
            255
        )

        pygame.draw.circle(
            screen,
            color,
            (int(star["x"]), int(star["y"])),
            star["size"]
        )

    # Decorative glowing circles

    glow = pygame.Surface(
        (WIDTH, HEIGHT),
        pygame.SRCALPHA
    )

    pygame.draw.circle(
        glow,
        (100, 20, 180, 20),
        (WIDTH // 2, HEIGHT // 2),
        250
    )

    screen.blit(glow, (0, 0))


# ============================================================
# TEXT FUNCTIONS
# ============================================================

def draw_text(text, font, color, x, y, center=True):

    surface = font.render(
        str(text),
        True,
        color
    )

    rect = surface.get_rect()

    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)

    screen.blit(surface, rect)


def draw_glow_text(text, font, color, x, y):

    draw_text(
        text,
        font,
        DARK_PURPLE,
        x + 3,
        y + 3
    )

    draw_text(
        text,
        font,
        color,
        x,
        y
    )


# ============================================================
# BUTTON SYSTEM
# ============================================================

class Button:

    def __init__(self, x, y, w, h, text):

        self.rect = pygame.Rect(x, y, w, h)
        self.text = text

    def draw(self):

        mouse = pygame.mouse.get_pos()

        hovered = self.rect.collidepoint(mouse)

        color = LIGHT_PURPLE if hovered else PURPLE

        pygame.draw.rect(
            screen,
            DARK_PURPLE,
            self.rect.inflate(8, 8),
            border_radius=14
        )

        pygame.draw.rect(
            screen,
            color,
            self.rect,
            border_radius=12
        )

        pygame.draw.rect(
            screen,
            WHITE,
            self.rect,
            2,
            border_radius=12
        )

        draw_text(
            self.text,
            FONT_MEDIUM,
            WHITE,
            self.rect.centerx,
            self.rect.centery
        )

    def clicked(self, event):

        return (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        )


# ============================================================
# BUTTONS
# ============================================================

start_button = Button(280, 260, 240, 55, "START GAME")

sound_button = Button(280, 335, 110, 45, "SOUND")

music_button = Button(410, 335, 110, 45, "MUSIC")

exit_button = Button(280, 400, 240, 50, "EXIT GAME")

resume_button = Button(280, 310, 240, 55, "RESUME")

restart_button = Button(280, 380, 240, 55, "RESTART")

menu_button = Button(280, 450, 240, 50, "MAIN MENU")


# ============================================================
# PARTICLE SYSTEM
# ============================================================

class Particle:

    def __init__(self, x, y):

        self.x = x
        self.y = y

        self.vx = random.uniform(-140, 140)
        self.vy = random.uniform(-140, 140)

        self.life = random.uniform(0.3, 0.7)
        self.max_life = self.life

        self.size = random.randint(2, 5)

        self.color = random.choice([
            PURPLE,
            LIGHT_PURPLE,
            GREEN,
            BLUE,
            WHITE
        ])

    def update(self, dt):

        self.x += self.vx * dt
        self.y += self.vy * dt

        self.life -= dt

    def draw(self):

        if self.life <= 0:
            return

        radius = max(
            1,
            int(self.size * self.life / self.max_life)
        )

        pygame.draw.circle(
            screen,
            self.color,
            (int(self.x), int(self.y)),
            radius
        )


def create_particles(x, y, amount=18):

    for i in range(amount):
        particles.append(Particle(x, y))


def update_particles(dt):

    for particle in particles[:]:

        particle.update(dt)

        if particle.life <= 0:
            particles.remove(particle)

        else:
            particle.draw()


# ============================================================
# FOOD SYSTEM
# ============================================================

food_animation = 0


def spawn_food():

    while True:

        position = (
            random.randint(0, COLS - 1),
            random.randint(0, ROWS - 1)
        )

        if position not in snake:
            return position


def draw_food(dt):

    global food_animation

    food_animation += dt * 5

    x = food[0] * CELL + CELL // 2

    y = (
        BOARD_Y
        + food[1] * CELL
        + CELL // 2
    )

    pulse = abs(math.sin(food_animation)) * 4

    radius = int(7 + pulse)

    # Glow

    glow = pygame.Surface(
        (CELL * 3, CELL * 3),
        pygame.SRCALPHA
    )

    pygame.draw.circle(
        glow,
        (255, 60, 100, 55),
        (CELL * 3 // 2, CELL * 3 // 2),
        20
    )

    screen.blit(
        glow,
        (x - CELL * 3 // 2, y - CELL * 3 // 2)
    )

    pygame.draw.circle(
        screen,
        RED,
        (x, y),
        radius
    )

    pygame.draw.circle(
        screen,
        WHITE,
        (x - 3, y - 3),
        2
    )


# ============================================================
# SNAKE SYSTEM
# ============================================================

def reset_game():

    global snake
    global direction
    global next_direction
    global score
    global level
    global move_timer
    global move_delay
    global particles
    global food
    global STATE

    snake = [
        (10, 12),
        (9, 12),
        (8, 12),
        (7, 12),
        (6, 12)
    ]

    direction = (1, 0)
    next_direction = (1, 0)

    score = 0
    level = 1

    move_timer = 0
    move_delay = 130

    particles = []

    food = spawn_food()

    STATE = "PLAYING"


def draw_snake():

    for index, segment in enumerate(snake):

        x = segment[0] * CELL + CELL // 2

        y = (
            BOARD_Y
            + segment[1] * CELL
            + CELL // 2
        )

        if index == 0:

            color = LIGHT_PURPLE
            radius = 11

            # Head glow

            glow = pygame.Surface(
                (CELL * 3, CELL * 3),
                pygame.SRCALPHA
            )

            pygame.draw.circle(
                glow,
                (150, 60, 255, 65),
                (CELL * 3 // 2, CELL * 3 // 2),
                18
            )

            screen.blit(
                glow,
                (x - CELL * 3 // 2, y - CELL * 3 // 2)
            )

        else:

            color = PURPLE

            radius = max(
                5,
                10 - index // 30
            )

        pygame.draw.circle(
            screen,
            color,
            (x, y),
            radius
        )

        pygame.draw.circle(
            screen,
            WHITE,
            (x, y),
            radius,
            1
        )

    # Snake eyes

    if snake:

        hx = snake[0][0] * CELL + CELL // 2
        hy = BOARD_Y + snake[0][1] * CELL + CELL // 2

        if direction == (1, 0):
            eyes = [(hx + 4, hy - 4), (hx + 4, hy + 4)]

        elif direction == (-1, 0):
            eyes = [(hx - 4, hy - 4), (hx - 4, hy + 4)]

        elif direction == (0, -1):
            eyes = [(hx - 4, hy - 4), (hx + 4, hy - 4)]

        else:
            eyes = [(hx - 4, hy + 4), (hx + 4, hy + 4)]

        for eye in eyes:

            pygame.draw.circle(
                screen,
                WHITE,
                eye,
                2
            )


# ============================================================
# BOARD
# ============================================================

def draw_board():

    board = pygame.Rect(
        0,
        BOARD_Y,
        WIDTH,
        BOARD_H
    )

    pygame.draw.rect(
        screen,
        (19, 13, 35),
        board
    )

    # Grid lines

    for x in range(0, WIDTH, CELL):

        pygame.draw.line(
            screen,
            (35, 25, 55),
            (x, BOARD_Y),
            (x, HEIGHT)
        )

    for y in range(BOARD_Y, HEIGHT, CELL):

        pygame.draw.line(
            screen,
            (35, 25, 55),
            (0, y),
            (WIDTH, y)
        )

    pygame.draw.rect(
        screen,
        PURPLE,
        board,
        3
    )


# ============================================================
# GAME INFORMATION
# ============================================================

def draw_game_info():

    draw_text(
        "SITOTA HUB",
        FONT_MEDIUM,
        LIGHT_PURPLE,
        110,
        25
    )

    draw_text(
        f"SCORE: {score}",
        FONT_MEDIUM,
        WHITE,
        300,
        25
    )

    draw_text(
        f"LEVEL: {level}",
        FONT_MEDIUM,
        GREEN,
        480,
        25
    )

    draw_text(
        f"BEST: {high_score}",
        FONT_MEDIUM,
        YELLOW,
        680,
        25
    )

    draw_text(
        "P: PAUSE   R: RESTART   A: AUTO SPEED",
        FONT_SMALL,
        LIGHT_PURPLE,
        WIDTH // 2,
        72
    )


# ============================================================
# GAME OVER
# ============================================================

def game_over():

    global STATE
    global high_score

    STATE = "GAMEOVER"

    if score > high_score:

        high_score = score

        save_high_score()

    play_sound(gameover_sound)


# ============================================================
# SNAKE MOVEMENT
# ============================================================

def move_snake():

    global snake
    global direction
    global food
    global score
    global level
    global move_delay

    direction = next_direction

    head_x = snake[0][0] + direction[0]
    head_y = snake[0][1] + direction[1]

    new_head = (head_x, head_y)

    # Check food

    eating = new_head == food

    # Wall collision

    if (
        head_x < 0
        or head_x >= COLS
        or head_y < 0
        or head_y >= ROWS
    ):

        game_over()
        return

    # Self collision

    body = snake if eating else snake[:-1]

    if new_head in body:

        game_over()
        return

    snake.insert(0, new_head)

    if eating:

        score += 10

        play_sound(eat_sound)

        food_x = food[0] * CELL + CELL // 2

        food_y = (
            BOARD_Y
            + food[1] * CELL
            + CELL // 2
        )

        create_particles(food_x, food_y, 25)

        food = spawn_food()

        new_level = score // 50 + 1

        if new_level > level:

            level = new_level

            play_sound(level_sound)

        move_delay = max(
            45,
            130 - (level - 1) * 8
        )

    else:

        snake.pop()


# ============================================================
# GAME UPDATE
# ============================================================

def update_game(dt):

    global move_timer
    global move_delay

    if AUTO_SPEED:

        move_delay = max(
            40,
            130 - score // 10
        )

    move_timer += dt * 1000

    while move_timer >= move_delay:

        move_timer -= move_delay

        move_snake()

        if STATE != "PLAYING":
            break


# ============================================================
# MAIN MENU
# ============================================================

def draw_menu():

    draw_glow_text(
        "SITOTA HUB",
        FONT_TITLE,
        LIGHT_PURPLE,
        WIDTH // 2,
        110
    )

    draw_text(
        "SNAKE GAME ULTIMATE",
        FONT_MEDIUM,
        WHITE,
        WIDTH // 2,
        170
    )

    # Animated snake decoration

    t = pygame.time.get_ticks() / 500

    for i in range(8):

        x = 270 + i * 35

        y = 210 + int(
            math.sin(t + i * 0.5) * 8
        )

        pygame.draw.circle(
            screen,
            PURPLE,
            (x, y),
            11
        )

    start_button.draw()

    sound_button.text = (
        "SOUND ON" if SOUND_ON else "SOUND OFF"
    )

    music_button.text = (
        "MUSIC ON" if MUSIC_ON else "MUSIC OFF"
    )

    sound_button.draw()
    music_button.draw()
    exit_button.draw()

    draw_text(
        f"PERSONAL BEST: {high_score}",
        FONT_MEDIUM,
        GREEN,
        WIDTH // 2,
        500
    )

    draw_text(
        "USE ARROW KEYS OR WASD TO PLAY",
        FONT_SMALL,
        LIGHT_PURPLE,
        WIDTH // 2,
        550
    )


# ============================================================
# PAUSE MENU
# ============================================================

def draw_pause():

    overlay = pygame.Surface(
        (WIDTH, HEIGHT),
        pygame.SRCALPHA
    )

    overlay.fill((0, 0, 0, 180))

    screen.blit(overlay, (0, 0))

    draw_glow_text(
        "GAME PAUSED",
        FONT_TITLE,
        LIGHT_PURPLE,
        WIDTH // 2,
        200
    )

    resume_button.draw()
    restart_button.draw()
    menu_button.draw()


# ============================================================
# GAME OVER SCREEN
# ============================================================

def draw_gameover():

    overlay = pygame.Surface(
        (WIDTH, HEIGHT),
        pygame.SRCALPHA
    )

    overlay.fill((0, 0, 0, 190))

    screen.blit(overlay, (0, 0))

    draw_glow_text(
        "GAME OVER",
        FONT_TITLE,
        RED,
        WIDTH // 2,
        190
    )

    draw_text(
        f"YOUR SCORE: {score}",
        FONT_BIG,
        WHITE,
        WIDTH // 2,
        270
    )

    draw_text(
        f"PERSONAL BEST: {high_score}",
        FONT_MEDIUM,
        GREEN,
        WIDTH // 2,
        320
    )

    restart_button.draw()
    menu_button.draw()


# ============================================================
# MAIN GAME LOOP
# ============================================================

running = True

while running:

    dt = min(clock.tick(FPS) / 1000, 0.05)

    # Background

    draw_background(dt)

    # ========================================================
    # EVENTS
    # ========================================================

    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            save_high_score()

            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:

                if STATE == "PLAYING":
                    STATE = "PAUSED"

                elif STATE == "PAUSED":
                    STATE = "PLAYING"

                elif STATE in ("MENU", "GAMEOVER"):
                    running = False

            # Playing controls

            if STATE == "PLAYING":

                if event.key in (
                    pygame.K_UP,
                    pygame.K_w
                ):

                    if direction != (0, 1):
                        next_direction = (0, -1)

                elif event.key in (
                    pygame.K_DOWN,
                    pygame.K_s
                ):

                    if direction != (0, -1):
                        next_direction = (0, 1)

                elif event.key in (
                    pygame.K_LEFT,
                    pygame.K_a
                ):

                    if direction != (1, 0):
                        next_direction = (-1, 0)

                elif event.key in (
                    pygame.K_RIGHT,
                    pygame.K_d
                ):

                    if direction != (-1, 0):
                        next_direction = (1, 0)

                elif event.key == pygame.K_p:

                    STATE = "PAUSED"

                elif event.key == pygame.K_r:

                    reset_game()

                elif event.key == pygame.K_m:

                    MUSIC_ON = not MUSIC_ON

                elif event.key == pygame.K_n:

                    SOUND_ON = not SOUND_ON

                elif event.key == pygame.K_f:

                    AUTO_SPEED = not AUTO_SPEED

            # Pause controls

            elif STATE == "PAUSED":

                if event.key == pygame.K_p:
                    STATE = "PLAYING"

                elif event.key == pygame.K_r:
                    reset_game()

            # Game over controls

            elif STATE == "GAMEOVER":

                if event.key == pygame.K_r:
                    reset_game()

                elif event.key == pygame.K_RETURN:
                    STATE = "MENU"

        # ====================================================
        # MENU BUTTONS
        # ====================================================

        if STATE == "MENU":

            if start_button.clicked(event):

                play_sound(click_sound)
                reset_game()

            elif sound_button.clicked(event):

                SOUND_ON = not SOUND_ON

            elif music_button.clicked(event):

                MUSIC_ON = not MUSIC_ON

            elif exit_button.clicked(event):

                running = False

        # ====================================================
        # PAUSE BUTTONS
        # ====================================================

        elif STATE == "PAUSED":

            if resume_button.clicked(event):

                STATE = "PLAYING"

            elif restart_button.clicked(event):

                reset_game()

            elif menu_button.clicked(event):

                STATE = "MENU"

        # ====================================================
        # GAME OVER BUTTONS
        # ====================================================

        elif STATE == "GAMEOVER":

            if restart_button.clicked(event):

                reset_game()

            elif menu_button.clicked(event):

                STATE = "MENU"

    # ========================================================
    # DRAW SCREENS
    # ========================================================

    if STATE == "MENU":

        draw_menu()

    elif STATE == "PLAYING":

        update_game(dt)

        draw_board()

        draw_game_info()

        draw_food(dt)

        draw_snake()

        update_particles(dt)

        draw_text(
            f"AUTO SPEED: {'ON' if AUTO_SPEED else 'OFF'}",
            FONT_SMALL,
            YELLOW,
            WIDTH // 2,
            HEIGHT - 15
        )

    elif STATE == "PAUSED":

        draw_board()

        draw_game_info()

        draw_food(dt)

        draw_snake()

        update_particles(dt)

        draw_pause()

    elif STATE == "GAMEOVER":

        draw_board()

        draw_snake()

        draw_food(dt)

        update_particles(dt)

        draw_gameover()

    pygame.display.flip()


# ============================================================
# EXIT
# ============================================================

save_high_score()

pygame.quit()

sys.exit()
