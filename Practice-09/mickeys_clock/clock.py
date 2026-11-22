from datetime import datetime
from functools import lru_cache
from pathlib import Path
import math

import pygame

CENTER = (240, 235)
IMAGES = Path(__file__).parent / "images"


def draw_hand(screen, hand, length, angle):
    # Pygame rotates counterclockwise. Clock angles increase clockwise.
    rotated = pygame.transform.rotate(hand, -angle)
    radians = math.radians(angle)
    offset = pygame.Vector2(math.sin(radians), -math.cos(radians)) * length / 2
    screen.blit(rotated, rotated.get_rect(center=pygame.Vector2(CENTER) + offset))


def draw_clock(screen, font):
    now = datetime.now()
    screen.fill("#e9eff5")
    pygame.draw.circle(screen, "#243249", CENTER, 191)
    pygame.draw.circle(screen, "#ffffff", CENTER, 185)
    for tick in range(60):
        angle = math.tau * tick / 60
        direction = pygame.Vector2(math.sin(angle), -math.cos(angle))
        start = pygame.Vector2(CENTER) + direction * (159 if tick % 5 == 0 else 169)
        end = pygame.Vector2(CENTER) + direction * 176
        pygame.draw.line(screen, "#243249", start, end, 3 if tick % 5 == 0 else 1)

    draw_hand(screen, right_hand(), 110, now.minute * 6)
    draw_hand(screen, left_hand(), 155, now.second * 6)
    pygame.draw.circle(screen, "#243249", CENTER, 6)
    time_label = font.render(now.strftime("%M:%S"), True, "#243249")
    screen.blit(time_label, time_label.get_rect(center=(240, 475)))


@lru_cache(maxsize=1)
def right_hand():
    return pygame.image.load(str(IMAGES / "right_glove.png")).convert_alpha()


@lru_cache(maxsize=1)
def left_hand():
    return pygame.image.load(str(IMAGES / "left_glove.png")).convert_alpha()
