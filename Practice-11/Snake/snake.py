import pygame
import random

pygame.init()

# Screen settings
WIDTH = 600
HEIGHT = 400
BLOCK = 20

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Practice 11 Snake")

clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 22)

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)

# NEW: Practice 11 - Different food colors
ORANGE = (255, 165, 0)
PURPLE = (160, 32, 240)

# Game variables
score = 0
level = 1
speed = 8
foods_eaten = 0

# Initial snake position
snake = [(300, 200), (280, 200), (260, 200)]

# Initial movement direction
dx = BLOCK
dy = 0

# NEW: Food lifetime in milliseconds
FOOD_LIFETIME = 5000


# Generate random food
def generate_food():

    # Find all available positions inside the walls
    available = []

    for x in range(BLOCK, WIDTH - BLOCK, BLOCK):
        for y in range(BLOCK, HEIGHT - BLOCK, BLOCK):

            if (x, y) not in snake:
                available.append((x, y))

    # Check if the board is full
    if not available:
        return None

    position = random.choice(available)

    # NEW: Randomly select food weight
    weight = random.choices(
        [1, 2, 3],
        weights=[60, 30, 10],
        k=1
    )[0]

    # NEW: Select food color based on its weight
    if weight == 1:
        color = RED

    elif weight == 2:
        color = ORANGE

    else:
        color = PURPLE

    # NEW: Save food creation time
    spawn_time = pygame.time.get_ticks()

    return position, weight, color, spawn_time


# Generate the first food
food = generate_food()

running = True

# Main game loop
while running:

    direction_changed = False

    # Handle keyboard events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:

            # Allow only one direction change per frame
            if not direction_changed:

                if event.key == pygame.K_UP and dy == 0:
                    dx = 0
                    dy = -BLOCK
                    direction_changed = True

                elif event.key == pygame.K_DOWN and dy == 0:
                    dx = 0
                    dy = BLOCK
                    direction_changed = True

                elif event.key == pygame.K_LEFT and dx == 0:
                    dx = -BLOCK
                    dy = 0
                    direction_changed = True

                elif event.key == pygame.K_RIGHT and dx == 0:
                    dx = BLOCK
                    dy = 0
                    direction_changed = True

    if not running:
        break

    # NEW: Check if food lifetime has expired
    current_time = pygame.time.get_ticks()

    if current_time - food[3] >= FOOD_LIFETIME:
        food = generate_food()

    # Calculate the new head position
    head_x = snake[0][0] + dx
    head_y = snake[0][1] + dy

    new_head = (head_x, head_y)

    # Check collision with walls
    if (
        head_x < BLOCK
        or head_x >= WIDTH - BLOCK
        or head_y < BLOCK
        or head_y >= HEIGHT - BLOCK
    ):
        break

    # Check whether the snake eats food
    eating = new_head == food[0]

    # Check collision with the snake body
    body = snake if eating else snake[:-1]

    if new_head in body:
        break

    # Add the new head
    snake.insert(0, new_head)

    if eating:

        # NEW: Add food weight to the score
        score += food[1]

        # Count the number of eaten foods
        foods_eaten += 1

        # Increase level every 3 eaten foods
        if foods_eaten % 3 == 0:
            level += 1
            speed += 2

        # Generate new food
        food = generate_food()

        if food is None:
            break

    else:

        # Remove the tail if no food was eaten
        snake.pop()

    # Draw background
    screen.fill(BLACK)

    # Draw walls
    pygame.draw.rect(screen, WHITE, (0, 0, WIDTH, BLOCK))

    pygame.draw.rect(
        screen, WHITE,
        (0, HEIGHT - BLOCK, WIDTH, BLOCK)
    )

    pygame.draw.rect(screen, WHITE, (0, 0, BLOCK, HEIGHT))

    pygame.draw.rect(
        screen, WHITE,
        (WIDTH - BLOCK, 0, BLOCK, HEIGHT)
    )

    # Draw snake
    for x, y in snake:
        pygame.draw.rect(
            screen, GREEN,
            (x, y, BLOCK, BLOCK)
        )

    # NEW: Draw food using its selected color
    food_x, food_y = food[0]

    pygame.draw.rect(
        screen, food[2],
        (food_x, food_y, BLOCK, BLOCK)
    )

    # NEW: Calculate remaining food lifetime
    remaining = max(
        0,
        FOOD_LIFETIME - (pygame.time.get_ticks() - food[3])
    )

    # Display score
    score_text = font.render(
        f"Score: {score}", True, WHITE
    )

    screen.blit(score_text, (30, 25))

    # Display level
    level_text = font.render(
        f"Level: {level}", True, WHITE
    )

    screen.blit(level_text, (230, 25))

    # NEW: Display food timer
    timer_text = font.render(
        f"Food: {remaining / 1000:.1f}s",
        True, WHITE
    )

    screen.blit(timer_text, (420, 25))

    # Update display
    pygame.display.flip()

    # Control snake speed
    clock.tick(speed)

pygame.quit()