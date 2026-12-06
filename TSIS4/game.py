
import pygame
import random
import math
from array import array
from db import save_result, get_personal_best


BLOCK = 30
WIDTH = 600
HEIGHT = 420

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
ORANGE = (255, 165, 0)
PURPLE = (160, 32, 240)
DARK_RED = (139, 0, 0)
YELLOW = (255, 255, 0)
CYAN = (0, 255, 255)
BLUE = (0, 100, 255)
GRAY = (100, 100, 100)

FOOD_LIFETIME = 5000
POWERUP_LIFETIME = 8000
EFFECT_DURATION = 5000


def play_sound(frequency, enabled):
    if not enabled or not pygame.mixer.get_init():
        return

    rate, _, channels = pygame.mixer.get_init()
    samples = array("h")

    for i in range(int(rate * 0.12)):
        value = int(
            3000 * math.sin(2 * math.pi * frequency * i / rate)
        )

        for _ in range(channels):
            samples.append(value)

    sound = pygame.mixer.Sound(buffer=samples.tobytes())
    sound.play()


def run_game(username, settings):
    screen = pygame.display.get_surface()
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 20)

    snake_color = tuple(settings["snake_color"])

    score = 0
    level = 1
    speed = 8
    foods_eaten = 0

    personal_best = get_personal_best(username)

    x = (WIDTH // BLOCK // 2) * BLOCK
    y = (HEIGHT // BLOCK // 2) * BLOCK

    snake = [
        (x, y),
        (x - BLOCK, y),
        (x - 2 * BLOCK, y)
    ]

    dx = BLOCK
    dy = 0

    obstacles = []
    food = None
    poison = None
    powerup = None

    active_effect = None
    effect_end = 0
    shield = False

    next_powerup = pygame.time.get_ticks() + 5000

    cells = {
        (x, y)
        for x in range(BLOCK, WIDTH - BLOCK, BLOCK)
        for y in range(BLOCK, HEIGHT - BLOCK, BLOCK)
    }

    # Find free cells
    def free_positions():
        occupied = set(snake) | set(obstacles)

        if food is not None:
            occupied.add(food[0])

        if poison is not None:
            occupied.add(poison)

        if powerup is not None:
            occupied.add(powerup[0])

        return list(cells - occupied)

    # Normal food
    def generate_food():
        available = free_positions()

        if not available:
            return None

        weight = random.choices(
            [1, 2, 3],
            weights=[60, 30, 10],
            k=1
        )[0]

        colors = {
            1: RED,
            2: ORANGE,
            3: PURPLE
        }

        return (
            random.choice(available),
            weight,
            colors[weight],
            pygame.time.get_ticks()
        )

    # Poison food
    def generate_poison():
        available = free_positions()

        if available:
            return random.choice(available)

        return None

    # Power-ups
    def generate_powerup():
        available = free_positions()

        if not available:
            return None

        kind = random.choice([
            "boost", "slow", "shield"
        ])

        colors = {
            "boost": YELLOW,
            "slow": CYAN,
            "shield": BLUE
        }

        return (
            random.choice(available),
            kind,
            colors[kind],
            pygame.time.get_ticks()
        )

    # Check whether the arena remains connected
    def arena_connected(blocks):
        free = cells - set(blocks)

        if not free:
            return False

        start = snake[0]

        if start not in free:
            return False

        visited = {start}
        stack = [start]

        while stack:
            px, py = stack.pop()

            for mx, my in [
                (BLOCK, 0),
                (-BLOCK, 0),
                (0, BLOCK),
                (0, -BLOCK)
            ]:
                pos = (px + mx, py + my)

                if pos in free and pos not in visited:
                    visited.add(pos)
                    stack.append(pos)

        return visited == free

    # Generate obstacles
    def generate_obstacles():
        available = free_positions()
        hx, hy = snake[0]

        available = [
            pos for pos in available
            if abs(pos[0] - hx) + abs(pos[1] - hy)
            > BLOCK * 3
        ]

        random.shuffle(available)

        result = []
        count = min(level - 1, 10)

        for pos in available:
            candidate = result + [pos]

            if arena_connected(candidate):
                result.append(pos)

            if len(result) >= count:
                break

        return result

    # Wall collision
    def hits_wall(pos):
        return pos not in cells

    food = generate_food()
    poison = generate_poison()

    # Main game loop
    while True:

        direction_changed = False

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return None

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    return None

                if not direction_changed:

                    if event.key == pygame.K_UP and dy == 0:
                        dx, dy = 0, -BLOCK
                        direction_changed = True

                    elif event.key == pygame.K_DOWN and dy == 0:
                        dx, dy = 0, BLOCK
                        direction_changed = True

                    elif event.key == pygame.K_LEFT and dx == 0:
                        dx, dy = -BLOCK, 0
                        direction_changed = True

                    elif event.key == pygame.K_RIGHT and dx == 0:
                        dx, dy = BLOCK, 0
                        direction_changed = True

        current_time = pygame.time.get_ticks()

        # Food timer
        if food is None:
            food = generate_food()

        elif current_time - food[3] >= FOOD_LIFETIME:
            food = None
            food = generate_food()

        if food is None:
            break

        # Spawn power-up
        if powerup is None and current_time >= next_powerup:
            powerup = generate_powerup()

        # Power-up expiration
        if powerup is not None:
            if current_time - powerup[3] >= POWERUP_LIFETIME:
                powerup = None
                next_powerup = current_time + 5000

        # Effect expiration
        if active_effect is not None:
            if current_time >= effect_end:
                active_effect = None

        # Calculate new head
        new_head = (
            snake[0][0] + dx,
            snake[0][1] + dy
        )

        eating = new_head == food[0]
        body = snake if eating else snake[:-1]

        # Obstacle collision
        if new_head in obstacles:
            break

        # Wall and self-collision
        if hits_wall(new_head) or new_head in body:

            if not shield:
                break

            shield = False

            play_sound(400, settings["sound"])

            safe_direction = False

            for mx, my in [
                (-dy, dx),
                (dy, -dx)
            ]:
                candidate = (
                    snake[0][0] + mx,
                    snake[0][1] + my
                )

                candidate_body = (
                    snake if candidate == food[0]
                    else snake[:-1]
                )

                if (
                    not hits_wall(candidate)
                    and candidate not in candidate_body
                    and candidate not in obstacles
                ):
                    dx, dy = mx, my
                    new_head = candidate
                    safe_direction = True
                    break

            if not safe_direction:
                clock.tick(speed)
                continue

        eating = new_head == food[0]

        # Move snake
        snake.insert(0, new_head)

        # Eat normal food
        if eating:
            score += food[1]
            foods_eaten += 1

            play_sound(700, settings["sound"])

            food = None

            # Level progression
            if foods_eaten % 3 == 0:
                level += 1
                speed += 2

                if level >= 3:
                    obstacles = []
                    obstacles = generate_obstacles()

            food = generate_food()

            if food is None:
                break

        else:
            snake.pop()

        # Eat poison
        if new_head == poison:
            snake = snake[:-2]

            play_sound(180, settings["sound"])

            if len(snake) <= 1:
                break

            poison = None
            poison = generate_poison()

        # Collect power-up
        if powerup is not None:
            if new_head == powerup[0]:

                kind = powerup[1]

                if kind == "shield":
                    shield = True

                else:
                    active_effect = kind
                    effect_end = current_time + EFFECT_DURATION

                play_sound(1000, settings["sound"])

                powerup = None
                next_powerup = current_time + 5000

        # Draw background
        screen.fill(BLACK)

        # Grid overlay
        if settings["grid"]:

            for gx in range(BLOCK, WIDTH, BLOCK):
                pygame.draw.line(
                    screen, (40, 40, 40),
                    (gx, BLOCK),
                    (gx, HEIGHT - BLOCK)
                )

            for gy in range(BLOCK, HEIGHT, BLOCK):
                pygame.draw.line(
                    screen, (40, 40, 40),
                    (BLOCK, gy),
                    (WIDTH - BLOCK, gy)
                )

        # Border walls
        pygame.draw.rect(
            screen, WHITE,
            (0, 0, WIDTH, BLOCK)
        )

        pygame.draw.rect(
            screen, WHITE,
            (0, HEIGHT - BLOCK, WIDTH, BLOCK)
        )

        pygame.draw.rect(
            screen, WHITE,
            (0, 0, BLOCK, HEIGHT)
        )

        pygame.draw.rect(
            screen, WHITE,
            (WIDTH - BLOCK, 0, BLOCK, HEIGHT)
        )

        # Obstacles
        for ox, oy in obstacles:
            pygame.draw.rect(
                screen, GRAY,
                (ox, oy, BLOCK, BLOCK)
            )

        # Snake
        for sx, sy in snake:
            pygame.draw.rect(
                screen, snake_color,
                (sx, sy, BLOCK - 1, BLOCK - 1)
            )

        # Shield outline
        if shield:
            hx, hy = snake[0]

            pygame.draw.rect(
                screen, BLUE,
                (hx, hy, BLOCK, BLOCK), 3
            )

        # Normal food
        fx, fy = food[0]

        pygame.draw.rect(
            screen, food[2],
            (fx, fy, BLOCK, BLOCK)
        )

        # Poison food
        if poison is not None:
            px, py = poison

            pygame.draw.rect(
                screen, DARK_RED,
                (px, py, BLOCK, BLOCK)
            )

            pygame.draw.line(
                screen, WHITE,
                (px + 7, py + 7),
                (px + 23, py + 23), 2
            )

            pygame.draw.line(
                screen, WHITE,
                (px + 23, py + 7),
                (px + 7, py + 23), 2
            )

        # Power-up
        if powerup is not None:
            px, py = powerup[0]

            pygame.draw.rect(
                screen, powerup[2],
                (px, py, BLOCK, BLOCK)
            )

        # Display information
        remaining = max(
            0,
            FOOD_LIFETIME -
            (pygame.time.get_ticks() - food[3])
        )

        score_text = font.render(
            f"Score: {score}", True, BLACK
        )

        level_text = font.render(
            f"Level: {level}", True, BLACK
        )

        timer_text = font.render(
            f"Food: {remaining / 1000:.1f}s",
            True, BLACK
        )

        best_text = font.render(
            f"Best: {max(personal_best, score)}",
            True, BLACK
        )

        screen.blit(score_text, (30, 3))
        screen.blit(level_text, (230, 3))
        screen.blit(timer_text, (420, 3))
        screen.blit(best_text, (30, HEIGHT - 26))

        # Active effect information
        if active_effect is not None:

            effect_remaining = max(
                0, effect_end - current_time
            )

            effect_text = font.render(
                f"{active_effect.upper()} "
                f"{effect_remaining / 1000:.1f}s",
                True, BLACK
            )

            screen.blit(
                effect_text, (230, HEIGHT - 26)
            )

        if shield:
            shield_text = font.render(
                "SHIELD", True, BLUE
            )

            screen.blit(
                shield_text, (450, HEIGHT - 26)
            )

        pygame.display.flip()

        # Speed effects
        current_speed = speed

        if active_effect == "boost":
            current_speed = speed + 5

        elif active_effect == "slow":
            current_speed = max(3, speed - 4)

        clock.tick(current_speed)

    # Game over
    play_sound(120, settings["sound"])

    save_result(username, score, level)

    personal_best = max(personal_best, score)

    return score, level, personal_best
