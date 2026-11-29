import pygame
import sys
from pygame.locals import *
import random
import time

# Initializing Pygame
pygame.init()

# Background music
pygame.mixer.music.load("background.wav")
pygame.mixer.music.set_volume(0.3)
pygame.mixer.music.play(-1)

# Setting up FPS
FPS = 60
FramePerSec = pygame.time.Clock()

# Creating colors
BLUE = (0, 0, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
YELLOW = (255, 215, 0)  # NEW: Coin color

# Game variables
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600
SPEED = 5
SCORE = 0
COINS = 0  # NEW: Collected coins counter

# Setting up fonts
font = pygame.font.SysFont("Verdana", 60)
font_small = pygame.font.SysFont("Verdana", 20)
game_over = font.render("Game Over", True, BLACK)

# Loading background
background = pygame.image.load("AnimatedStreet.png")

# Creating the game window
DISPLAYSURF = pygame.display.set_mode((400, 600))
DISPLAYSURF.fill(WHITE)
pygame.display.set_caption("Racer")


# Enemy class
class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.image.load("Enemy.png")
        self.rect = self.image.get_rect()
        self.rect.center = (
            random.randint(40, SCREEN_WIDTH - 40), 0
        )

    def move(self):
        global SCORE

        self.rect.move_ip(0, SPEED)

        # Respawn enemy and increase score
        if self.rect.bottom > SCREEN_HEIGHT:
            SCORE += 1
            self.rect.center = (
                random.randint(40, SCREEN_WIDTH - 40), 0
            )


# Player class
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.image.load("Player.png")
        self.rect = self.image.get_rect()
        self.rect.center = (160, 520)

    def move(self):
        pressed_keys = pygame.key.get_pressed()

        # Move player to the left
        if pressed_keys[K_LEFT]:
            self.rect.move_ip(-5, 0)

        # Move player to the right
        if pressed_keys[K_RIGHT]:
            self.rect.move_ip(5, 0)

        # Keep the player inside the screen
        self.rect.clamp_ip(DISPLAYSURF.get_rect())


# NEW: Coin class
class Coin(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()

        # Create a transparent surface for the coin
        self.image = pygame.Surface((24, 24), pygame.SRCALPHA)

        # Draw a golden coin
        pygame.draw.circle(self.image, YELLOW, (12, 12), 12)
        pygame.draw.circle(self.image, (200, 150, 0), (12, 12), 9, 2)

        self.rect = self.image.get_rect()

        # Generate initial random position
        self.respawn()

    def respawn(self):
        # Generate a random position above the screen
        self.rect.center = (
            random.randint(40, SCREEN_WIDTH - 40),
            random.randint(-300, -20)
        )

    def move(self):
        # Move the coin down
        self.rect.move_ip(0, 4)

        # Respawn if the coin leaves the screen
        if self.rect.top > SCREEN_HEIGHT:
            self.respawn()


# Creating sprites
P1 = Player()
E1 = Enemy()
C1 = Coin()  # NEW: Create coin object

# Creating sprite groups
enemies = pygame.sprite.Group()
enemies.add(E1)

# NEW: Group for coins
coins = pygame.sprite.Group()
coins.add(C1)

all_sprites = pygame.sprite.Group()
all_sprites.add(P1)
all_sprites.add(E1)
all_sprites.add(C1)  # NEW: Add coin to all sprites

# Creating an event to increase enemy speed
INC_SPEED = pygame.USEREVENT + 1
pygame.time.set_timer(INC_SPEED, 1000)

# Main game loop
while True:

    # Handling events
    for event in pygame.event.get():

        if event.type == INC_SPEED:
            SPEED += 0.5

        if event.type == QUIT:
            pygame.quit()
            sys.exit()

    # Draw background
    DISPLAYSURF.blit(background, (0, 0))

    # Move all sprites
    for entity in all_sprites:
        entity.move()

    # NEW: Check collision between player and coin
    collected_coin = pygame.sprite.spritecollideany(P1, coins)

    if collected_coin:
        COINS += 1
        collected_coin.respawn()

    # Draw all sprites
    all_sprites.draw(DISPLAYSURF)

    # Display original score in the top left corner
    scores = font_small.render(f"Score: {SCORE}", True, BLACK)
    DISPLAYSURF.blit(scores, (10, 10))

    # NEW: Display collected coins in the top right corner
    coin_text = font_small.render(f"Coins: {COINS}", True, BLACK)

    DISPLAYSURF.blit(
        coin_text,
        (SCREEN_WIDTH - coin_text.get_width() - 10, 10)
    )

    # Check collision between player and enemy
    if pygame.sprite.spritecollideany(P1, enemies):

        pygame.mixer.Sound("crash.wav").play()
        time.sleep(1)

        DISPLAYSURF.fill(RED)
        DISPLAYSURF.blit(game_over, (30, 250))

        pygame.display.update()

        for entity in all_sprites:
            entity.kill()

        time.sleep(2)

        pygame.quit()
        sys.exit()

    # Update display
    pygame.display.update()
    FramePerSec.tick(FPS)