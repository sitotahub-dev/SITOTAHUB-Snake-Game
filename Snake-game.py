import pygame
import random
import sys

# Initialize pygame
pygame.init()

# Screen settings
WIDTH = 700
HEIGHT = 500
CELL_SIZE = 20

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("SITOTA HUB | Snake Game")

clock = pygame.time.Clock()

# Colors
PURPLE = (145, 70, 255)
DARK = (20, 15, 35)
WHITE = (255, 255, 255)
GREEN = (70, 230, 130)
RED = (255, 70, 100)
LIGHT_PURPLE = (190, 140, 255)

# Fonts
font = pygame.font.SysFont("Arial", 28, bold=True)
small_font = pygame.font.SysFont("Arial", 20)
big_font = pygame.font.SysFont("Arial", 55, bold=True)

# Snake
snake = [(200, 200), (180, 200), (160, 200)]
direction = (CELL_SIZE, 0)

# Food
food = (
    random.randrange(0, WIDTH // CELL_SIZE) * CELL_SIZE,
    random.randrange(0, HEIGHT // CELL_SIZE) * CELL_SIZE
)

score = 0
game_over = False
running = True

def draw_text(text, font_style, color, x, y):
    image = font_style.render(text, True, color)
    screen.blit(image, (x, y))

def create_food():
    while True:
        position = (
            random.randrange(0, WIDTH // CELL_SIZE) * CELL_SIZE,
            random.randrange(0, HEIGHT // CELL_SIZE) * CELL_SIZE
        )
        if position not in snake:
            return position

def reset_game():
    global snake, direction, food, score, game_over

    snake = [(200, 200), (180, 200), (160, 200)]
    direction = (CELL_SIZE, 0)
    food = create_food()
    score = 0
    game_over = False

def draw_game():
    screen.fill(DARK)

    # Score
    draw_text(f"SCORE: {score}", font, WHITE, 20, 15)

    # Snake
    for i, part in enumerate(snake):
        color = GREEN if i == 0 else PURPLE
        pygame.draw.rect(
            screen, color,
            (part[0], part[1], CELL_SIZE, CELL_SIZE),
            border_radius=5
        )

    # Food
    pygame.draw.circle(
        screen, RED,
        (food[0] + 10, food[1] + 10), 9
    )

    pygame.display.update()

# Main game loop
while running:

    clock.tick(12)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_UP and direction != (0, CELL_SIZE):
                direction = (0, -CELL_SIZE)

            elif event.key == pygame.K_DOWN and direction != (0, -CELL_SIZE):
                direction = (0, CELL_SIZE)

            elif event.key == pygame.K_LEFT and direction != (CELL_SIZE, 0):
                direction = (-CELL_SIZE, 0)

            elif event.key == pygame.K_RIGHT and direction != (-CELL_SIZE, 0):
                direction = (CELL_SIZE, 0)

            elif event.key == pygame.K_r and game_over:
                reset_game()

    if not game_over:

        # Move snake
        head_x = snake[0][0] + direction[0]
        head_y = snake[0][1] + direction[1]

        new_head = (head_x, head_y)

        snake.insert(0, new_head)

        # Eat food
        if new_head == food:
            score += 10
            food = create_food()
        else:
            snake.pop()

        # Check collision
        if (
            head_x < 0 or head_x >= WIDTH or
            head_y < 0 or head_y >= HEIGHT or
            new_head in snake[1:]
        ):
            game_over = True

    draw_game()

    # Game over screen
    if game_over:

        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(190)
        overlay.fill((10, 5, 20))
        screen.blit(overlay, (0, 0))

        title = big_font.render("GAME OVER!", True, RED)
        screen.blit(title, (WIDTH // 2 - 170, 170))

        draw_text(
            f"YOUR SCORE: {score}",
            font, WHITE, 250, 245
        )

        draw_text(
            "Press R to Restart",
            small_font, LIGHT_PURPLE, 265, 300
        )

        draw_text(
            "Press ESC to Quit",
            small_font, WHITE, 270, 340
        )

        pygame.display.update()

    keys = pygame.key.get_pressed()
    if keys[pygame.K_ESCAPE]:
        running = False

pygame.quit()
sys.exit()
