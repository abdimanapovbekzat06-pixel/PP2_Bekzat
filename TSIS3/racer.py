import pygame
import sys
from pygame.locals import *
import random
import time
from pathlib import Path

ASSETS = Path(__file__).resolve().parent / "assets"



# Setting up FPS
FPS = 60
FramePerSec = pygame.time.Clock()

# Creating colors
BLUE = (0, 0, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

# NEW: Practice 11 - Different coin colors
BRONZE = (184, 115, 51)
SILVER = (192, 192, 192)
GOLD = (255, 215, 0)

# Game variables
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600
LANES = [90, 200, 310]
SPEED = 5
SCORE = 0
COINS = 0
SLOW_UNTIL = 0
BOOST_UNTIL = 0
ACTIVE_POWER = None
POWER_UNTIL = 0
POWER_BONUS = 0
DISTANCE = 0
FINISH_DISTANCE = 5000
NEXT_CHECKPOINT = 1000
CHECKPOINT_UNTIL = 0
CHECKPOINT_BONUS = 0

# NEW: Practice 11 - Increase speed every 5 coin points
N = 5
NEXT_SPEED_UP = N

# Setting up fonts
font = pygame.font.SysFont("Verdana", 60)
font_small = pygame.font.SysFont("Verdana", 20)
coin_font = pygame.font.SysFont("Verdana", 12, bold=True)

game_over = font.render("Game Over", True, BLACK)

# Loading background
background = pygame.image.load(ASSETS / "AnimatedStreet.png")

def get_road_speed():
    if ACTIVE_POWER == "Nitro" or pygame.time.get_ticks() < BOOST_UNTIL:
        return int(SPEED * 1.8)

    return SPEED

# Enemy class
class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.image.load(ASSETS / "Enemy.png")
        self.rect = self.image.get_rect()
        self.rect.center = (random.choice(LANES), -100)

    def move(self):
        global SCORE

        self.rect.move_ip(0, get_road_speed())

        if self.rect.top > SCREEN_HEIGHT:
            SCORE += 1
            self.kill()


# Player class
class Player(pygame.sprite.Sprite):
    def __init__(self, car_color="blue"):
        super().__init__()

        self.image = pygame.image.load(
            ASSETS / "Player.png"
        ).convert_alpha()

        colors = {
            "blue": (100, 150, 255),
            "red": (255, 80, 80),
            "green": (80, 255, 80)
        }

        self.image.fill(
            colors[car_color],
            special_flags=pygame.BLEND_RGB_MULT
        )

        self.rect = self.image.get_rect()
        self.rect.center = (160, 520)
    def move(self):
        pressed_keys = pygame.key.get_pressed()

        speed = 5

        if pygame.time.get_ticks() < SLOW_UNTIL:
            speed = 2

        elif pygame.time.get_ticks() < BOOST_UNTIL or ACTIVE_POWER == "Nitro":
            speed = 9

        if pressed_keys[K_LEFT]:
            self.rect.move_ip(-speed, 0)

        if pressed_keys[K_RIGHT]:
            self.rect.move_ip(speed, 0)

        self.rect.clamp_ip(DISPLAYSURF.get_rect())



# NEW: Practice 11 - Coins with different weights
class Coin(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()

        self.image = pygame.Surface((24, 24), pygame.SRCALPHA)
        self.rect = self.image.get_rect()

        self.respawn()

    def respawn(self):

        # NEW: Randomly select the coin value
        # Bronze: 60%, Silver: 30%, Gold: 10%
        self.weight = random.choices(
            [1, 2, 3],
            weights=[60, 30, 10],
            k=1
        )[0]

        # NEW: Select color based on coin weight
        if self.weight == 1:
            self.color = BRONZE

        elif self.weight == 2:
            self.color = SILVER

        else:
            self.color = GOLD

        # Clear the previous coin image
        self.image.fill((0, 0, 0, 0))

        # Draw the coin
        pygame.draw.circle(
            self.image, self.color, (12, 12), 12
        )

        pygame.draw.circle(
            self.image, BLACK, (12, 12), 9, 1
        )

        # NEW: Display the coin value inside the coin
        value_text = coin_font.render(
            str(self.weight), True, BLACK
        )

        self.image.blit(
            value_text,
            value_text.get_rect(center=(12, 12))
        )

        # Generate a random position above the screen
        self.rect.center = (
            random.randint(40, SCREEN_WIDTH - 40),
            random.randint(-300, -20)
        )

    def move(self):

        # Move the coin down
        self.rect.move_ip(0, max(1, get_road_speed() - 1))

        # Generate a new coin if it leaves the screen
        if self.rect.top > SCREEN_HEIGHT:
            self.respawn()

class Obstacle(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()

        self.kind = random.choices(
            ["barrier", "oil", "moving", "nitro"],
            weights=[35, 35, 15, 15],
            k=1
        )[0]

        self.image = pygame.Surface((60, 30), pygame.SRCALPHA)

        if self.kind == "barrier":
            self.image.fill((255, 140, 0))

        elif self.kind == "oil":
            pygame.draw.ellipse(self.image, BLACK, (0, 0, 60, 30))

        elif self.kind == "moving":
            self.image.fill(RED)

        elif self.kind == "nitro":
            self.image.fill(BLUE)

        self.rect = self.image.get_rect()
        self.rect.center = (random.choice(LANES), -50)
        self.direction = 1

    def move(self):
        self.rect.move_ip(0, get_road_speed())

        if self.kind == "moving":
            self.rect.x += self.direction * 3

            if self.rect.centerx >= 310:
                self.direction = -1

            elif self.rect.centerx <= 90:
                self.direction = 1

        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

class PowerUp(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()

        self.kind = random.choice(["Nitro", "Shield", "Repair"])

        colors = {
            "Nitro": GOLD,
            "Shield": BLUE,
            "Repair": GREEN
        }

        self.image = pygame.Surface((36, 36), pygame.SRCALPHA)

        pygame.draw.circle(
            self.image, colors[self.kind], (18, 18), 18
        )

        text = coin_font.render(self.kind[0], True, WHITE)
        self.image.blit(text, text.get_rect(center=(18, 18)))

        self.rect = self.image.get_rect()
        self.rect.center = (random.choice(LANES), -50)

        self.created = pygame.time.get_ticks()

    def move(self):
        self.rect.move_ip(0, get_road_speed())

        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

        elif pygame.time.get_ticks() - self.created > 8000:
            self.kill()

def safe_spawn(obj, enemies, obstacles):
    occupied_lanes = set()

    for entity in list(enemies) + list(obstacles):

        if abs(entity.rect.centery - obj.rect.centery) < 150:

            lane = min(
                LANES,
                key=lambda x: abs(x - entity.rect.centerx)
            )

            occupied_lanes.add(lane)

    new_lane = min(
        LANES,
        key=lambda x: abs(x - obj.rect.centerx)
    )

    if new_lane in occupied_lanes:
        return False

    occupied_lanes.add(new_lane)

    return len(occupied_lanes) < len(LANES)

def end_game(finished=False):
    pygame.mixer.music.stop()

    for i in range(1, 5):
        pygame.time.set_timer(pygame.USEREVENT + i, 0)
        pygame.event.clear(pygame.USEREVENT + i)

    return {
        "score": SCORE + COINS * 10 + int(DISTANCE)
                + POWER_BONUS + CHECKPOINT_BONUS,
        "distance": int(DISTANCE),
        "coins": COINS,
        "finished": finished
    }

def run_game(screen, username, settings):
    global DISPLAYSURF, SPEED, SCORE, COINS
    global SLOW_UNTIL, BOOST_UNTIL
    global ACTIVE_POWER, POWER_UNTIL, POWER_BONUS
    global DISTANCE, NEXT_CHECKPOINT
    global CHECKPOINT_UNTIL, CHECKPOINT_BONUS
    global NEXT_SPEED_UP

    DISPLAYSURF = screen

    if settings["difficulty"] == "Easy":
        SPEED = 3
        enemy_interval = 1500
        obstacle_interval = 3500

    elif settings["difficulty"] == "Hard":
        SPEED = 7
        enemy_interval = 700
        obstacle_interval = 1500

    else:
        SPEED = 5
        enemy_interval = 1000
        obstacle_interval = 2500


    SCORE = 0
    COINS = 0
    SLOW_UNTIL = 0
    BOOST_UNTIL = 0
    ACTIVE_POWER = None
    POWER_UNTIL = 0
    POWER_BONUS = 0
    DISTANCE = 0
    NEXT_CHECKPOINT = 1000
    CHECKPOINT_UNTIL = 0
    CHECKPOINT_BONUS = 0
    NEXT_SPEED_UP = N

    if settings["sound"]:
        pygame.mixer.music.load(ASSETS / "background.wav")
        pygame.mixer.music.set_volume(0.3)
        pygame.mixer.music.play(-1)

    # Creating sprites
    P1 = Player(settings["car_color"])
    E1 = Enemy()
    C1 = Coin()

    # Creating sprite groups
    enemies = pygame.sprite.Group()
    enemies.add(E1)

    coins = pygame.sprite.Group()
    coins.add(C1)

    obstacles = pygame.sprite.Group()

    powerups = pygame.sprite.Group()

    all_sprites = pygame.sprite.Group()
    all_sprites.add(P1)
    all_sprites.add(E1)
    all_sprites.add(C1)

    SPAWN_OBSTACLE = pygame.USEREVENT + 1
    SPAWN_ENEMY = pygame.USEREVENT + 2
    DIFFICULTY_TIMER = pygame.USEREVENT + 3
    SPAWN_POWERUP = pygame.USEREVENT + 4

    pygame.time.set_timer(SPAWN_OBSTACLE, obstacle_interval)
    pygame.time.set_timer(SPAWN_ENEMY, enemy_interval)
    pygame.time.set_timer(DIFFICULTY_TIMER, 15000)
    pygame.time.set_timer(SPAWN_POWERUP, 6000)


    # Main game loop
    while True:

        # Handling events
        for event in pygame.event.get():

            if event.type == SPAWN_OBSTACLE:
                obstacle = Obstacle()

                if safe_spawn(obstacle, enemies, obstacles):
                    obstacles.add(obstacle)
                    all_sprites.add(obstacle)

            if event.type == SPAWN_ENEMY:
                enemy = Enemy()

                if safe_spawn(enemy, enemies, obstacles):
                    enemies.add(enemy)
                    all_sprites.add(enemy)

            if event.type == DIFFICULTY_TIMER:
                enemy_interval = max(500, enemy_interval - 100)
                obstacle_interval = max(1000, obstacle_interval - 250)

                pygame.time.set_timer(SPAWN_ENEMY, enemy_interval)
                pygame.time.set_timer(SPAWN_OBSTACLE, obstacle_interval)

            if event.type == SPAWN_POWERUP:
                power = PowerUp()

                if not pygame.sprite.spritecollideany(power, enemies):
                    if not pygame.sprite.spritecollideany(power, obstacles):
                        powerups.add(power)
                        all_sprites.add(power)

            if event.type == QUIT:
                end_game()
                return None

        # Draw background
        DISPLAYSURF.blit(background, (0, 0))

        # Move all sprites
        for entity in all_sprites:
            entity.move()

        DISTANCE += get_road_speed() / 10

        if DISTANCE >= NEXT_CHECKPOINT:
            CHECKPOINT_BONUS += 50
            NEXT_CHECKPOINT += 1000
            CHECKPOINT_UNTIL = pygame.time.get_ticks() + 2000

        # Check collision between player and coin
        collected_coin = pygame.sprite.spritecollideany(P1, coins)

        if collected_coin:

            # NEW: Add coin weight instead of 1 point
            COINS += collected_coin.weight

            # Generate a new random coin
            collected_coin.respawn()

            # NEW: Increase enemy speed every N coin points
            while COINS >= NEXT_SPEED_UP:
                SPEED += 1
                NEXT_SPEED_UP += N

        # Draw all sprites
        all_sprites.draw(DISPLAYSURF)

        # Display original score
        TOTAL_SCORE = (
            SCORE
            + COINS * 10
            + int(DISTANCE)
            + POWER_BONUS
            + CHECKPOINT_BONUS
        )

        scores = font_small.render(
            f"Score: {TOTAL_SCORE}", True, BLACK
        )

        DISPLAYSURF.blit(scores, (10, 10))

        # Display collected coin points
        coin_text = font_small.render(
            f"Coins: {COINS}", True, BLACK
        )

        DISPLAYSURF.blit(
            coin_text,
            (SCREEN_WIDTH - coin_text.get_width() - 10, 10)
        )

        # NEW: Display current enemy speed
        speed_text = font_small.render(
            f"Speed: {get_road_speed()}", True, BLACK
        )

        DISPLAYSURF.blit(speed_text, (10, 40))

        if ACTIVE_POWER == "Nitro":
            if pygame.time.get_ticks() >= POWER_UNTIL:
                ACTIVE_POWER = None

        collected_power = pygame.sprite.spritecollideany(P1, powerups)

        if collected_power and ACTIVE_POWER is None:

            if collected_power.kind == "Nitro":
                ACTIVE_POWER = "Nitro"
                POWER_UNTIL = pygame.time.get_ticks() + 4000

            elif collected_power.kind == "Shield":
                ACTIVE_POWER = "Shield"

            elif collected_power.kind == "Repair":
                if obstacles:
                    nearest = min(
                        obstacles,
                        key=lambda o: abs(o.rect.centery - P1.rect.centery)
                    )
                    nearest.kill()
                    print("Repair activated!")

            POWER_BONUS += 10
            collected_power.kill()

        hit = pygame.sprite.spritecollideany(P1, obstacles)

        if hit:
            if hit.kind == "oil":
                SLOW_UNTIL = pygame.time.get_ticks() + 3000
                print("Oil collision!")
                hit.kill()

            elif hit.kind == "nitro":
                BOOST_UNTIL = pygame.time.get_ticks() + 4000
                print("Nitro activated!")
                hit.kill()

            elif hit.kind in ["barrier", "moving"]:
                if ACTIVE_POWER == "Shield":
                    ACTIVE_POWER = None
                    hit.kill()
                    continue

                if settings["sound"]:
                    pygame.mixer.Sound(ASSETS / "crash.wav").play()

                return end_game()

        # Check collision between player and enemy
        enemy_hit = pygame.sprite.spritecollideany(P1, enemies)

        if enemy_hit:
            if ACTIVE_POWER == "Shield":
                ACTIVE_POWER = None
                enemy_hit.kill()
                continue

            if settings["sound"]:
                pygame.mixer.Sound(ASSETS / "crash.wav").play()

            return end_game()


        if pygame.time.get_ticks() < SLOW_UNTIL:
            slow_text = font_small.render("SLOWED!", True, RED)
            DISPLAYSURF.blit(slow_text, (10, 70))

        elif pygame.time.get_ticks() < BOOST_UNTIL:
            boost_text = font_small.render("BOOST!", True, BLUE)
            DISPLAYSURF.blit(boost_text, (10, 70))

        if ACTIVE_POWER == "Nitro":
            remaining = (POWER_UNTIL - pygame.time.get_ticks()) / 1000

            power_text = font_small.render(
                f"Nitro: {remaining:.1f}s", True, GOLD
            )

            DISPLAYSURF.blit(power_text, (10, 100))

        elif ACTIVE_POWER == "Shield":
            power_text = font_small.render(
                "Shield: Active", True, BLUE
            )

            DISPLAYSURF.blit(power_text, (10, 100))

        distance_text = font_small.render(
            f"Distance: {int(DISTANCE)} m", True, BLACK
        )
        DISPLAYSURF.blit(distance_text, (10, 130))

        remaining_text = font_small.render(
            f"Remaining: {max(0, FINISH_DISTANCE - int(DISTANCE))} m",
            True, BLACK
        )
        DISPLAYSURF.blit(remaining_text, (10, 160))

        if pygame.time.get_ticks() < CHECKPOINT_UNTIL:
            checkpoint_text = font_small.render(
                "CHECKPOINT +50!", True, GREEN
            )
            DISPLAYSURF.blit(checkpoint_text, (100, 250))


        if DISTANCE >= FINISH_DISTANCE:
            return end_game(True)
            

        # Update display
        pygame.display.update()
        FramePerSec.tick(FPS)