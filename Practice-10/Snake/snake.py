import pygame
import random

pygame.init()

# Screen settings
WIDTH = 600
HEIGHT = 400
BLOCK_SIZE = 20

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake")

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)

# Game settings
clock = pygame.time.Clock()
font = pygame.font.SysFont("Verdana", 20)

score = 0
level = 1
speed = 8

# Initial snake position
snake = [(300, 200), (280, 200), (260, 200)]

# Initial movement direction
dx = BLOCK_SIZE
dy = 0


# Generate food outside the snake and walls
def generate_food():
    free_cells = []

    for x in range(BLOCK_SIZE, WIDTH - BLOCK_SIZE, BLOCK_SIZE):
        for y in range(BLOCK_SIZE, HEIGHT - BLOCK_SIZE, BLOCK_SIZE):
            if (x, y) not in snake:
                free_cells.append((x, y))

    if not free_cells:
        return None

    return random.choice(free_cells)


food = generate_food()
running = True

# Main game loop
while running:

    # Handle keyboard events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_UP and dy == 0:
                dx = 0
                dy = -BLOCK_SIZE

            elif event.key == pygame.K_DOWN and dy == 0:
                dx = 0
                dy = BLOCK_SIZE

            elif event.key == pygame.K_LEFT and dx == 0:
                dx = -BLOCK_SIZE
                dy = 0

            elif event.key == pygame.K_RIGHT and dx == 0:
                dx = BLOCK_SIZE
                dy = 0

            # Allow only one direction change per frame
            else:
                continue

            break

    if not running:
        break

    # Calculate the new head position
    head = (snake[0][0] + dx, snake[0][1] + dy)

    # Check collision with walls
    if (
        head[0] < BLOCK_SIZE
        or head[0] >= WIDTH - BLOCK_SIZE
        or head[1] < BLOCK_SIZE
        or head[1] >= HEIGHT - BLOCK_SIZE
    ):
        running = False
        break

    # Check collision with the snake's body
    body = snake if head == food else snake[:-1]

    if head in body:
        running = False
        break

    # Add the new head
    snake.insert(0, head)

    # Check if the snake eats food
    if head == food:

        score += 1

        # Increase level after every 3 foods
        if score % 3 == 0:
            level += 1
            speed += 2

        # Generate new food
        food = generate_food()

        if food is None:
            running = False
            break

    else:
        # Remove the tail if no food was eaten
        snake.pop()

    # Draw background
    screen.fill(BLACK)

    # Draw walls
    pygame.draw.rect(
        screen, WHITE,
        (0, 0, WIDTH, HEIGHT),
        BLOCK_SIZE
    )

    # Draw the snake
    for x, y in snake:
        pygame.draw.rect(
            screen, GREEN,
            (x, y, BLOCK_SIZE, BLOCK_SIZE)
        )

    # Draw food
    pygame.draw.rect(
        screen, RED,
        (food[0], food[1], BLOCK_SIZE, BLOCK_SIZE)
    )

    # Display score
    score_text = font.render(
        f"Score: {score}", True, WHITE
    )
    screen.blit(score_text, (25, 25))

    # Display level
    level_text = font.render(
        f"Level: {level}", True, WHITE
    )
    screen.blit(
        level_text,
        (WIDTH - level_text.get_width() - 25, 25)
    )

    # Update the screen
    pygame.display.flip()

    # Control snake speed
    clock.tick(speed)

pygame.quit()