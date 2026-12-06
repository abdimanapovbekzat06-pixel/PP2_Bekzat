
import pygame
import json
from pathlib import Path
from game import run_game
from db import get_leaderboard


pygame.mixer.pre_init(44100, -16, 1, 512)
pygame.init()

WIDTH = 600
HEIGHT = 420

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("TSIS 4 - Snake Game")

clock = pygame.time.Clock()

font = pygame.font.SysFont("Arial", 24)
small_font = pygame.font.SysFont("Arial", 18)
title_font = pygame.font.SysFont("Arial", 40)

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 200, 0)
GRAY = (60, 60, 60)
RED = (255, 60, 60)

SETTINGS_FILE = Path(__file__).with_name("settings.json")

DEFAULT_SETTINGS = {
    "snake_color": [0, 255, 0],
    "grid": False,
    "sound": True
}


# Load settings
def load_settings():
    try:
        with open(SETTINGS_FILE, "r") as file:
            data = json.load(file)

        return {**DEFAULT_SETTINGS, **data}

    except (OSError, ValueError, TypeError):
        return DEFAULT_SETTINGS.copy()


# Save settings
def save_settings():
    with open(SETTINGS_FILE, "w") as file:
        json.dump(settings, file, indent=4)


settings = load_settings()


# Draw centered text
def draw_text(text, y, color=WHITE, used_font=None):
    if used_font is None:
        used_font = font

    label = used_font.render(text, True, color)

    screen.blit(
        label,
        label.get_rect(center=(WIDTH // 2, y))
    )


# Draw button
def draw_button(text, x, y, w, h):
    rect = pygame.Rect(x, y, w, h)

    color = GRAY

    if rect.collidepoint(pygame.mouse.get_pos()):
        color = (90, 90, 90)

    pygame.draw.rect(
        screen, color, rect, border_radius=8
    )

    label = font.render(text, True, WHITE)

    screen.blit(
        label,
        label.get_rect(center=rect.center)
    )

    return rect


# Leaderboard screen
def show_leaderboard():
    results = get_leaderboard()

    while True:
        screen.fill(BLACK)

        draw_text(
            "LEADERBOARD", 30, GREEN, title_font
        )

        headers = [
            "Rank", "Username", "Score", "Level", "Date"
        ]

        positions = [20, 80, 280, 350, 420]

        for header, x in zip(headers, positions):
            text = small_font.render(
                header, True, GREEN
            )

            screen.blit(text, (x, 65))

        pygame.draw.line(
            screen, GRAY, (20, 90), (580, 90)
        )

        for i, result in enumerate(results):
            name, score, level, date = result

            values = [
                str(i + 1),
                name[:18],
                str(score),
                str(level),
                date.strftime("%d.%m.%Y")
            ]

            for value, x in zip(values, positions):
                text = small_font.render(
                    value, True, WHITE
                )

                screen.blit(
                    text, (x, 100 + i * 25)
                )

        if not results:
            draw_text("No results yet", 200)

        back = draw_button(
            "Back", 200, 365, 200, 40
        )

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.MOUSEBUTTONDOWN:

                if back.collidepoint(event.pos):
                    return True

        pygame.display.flip()
        clock.tick(60)


# Settings screen
def show_settings():

    color_names = ["R", "G", "B"]

    while True:
        screen.fill(BLACK)

        draw_text(
            "SETTINGS", 35, GREEN, title_font
        )

        grid_button = draw_button(
            "Grid: " + ("ON" if settings["grid"] else "OFF"),
            150, 75, 300, 40
        )

        sound_button = draw_button(
            "Sound: " + ("ON" if settings["sound"] else "OFF"),
            150, 125, 300, 40
        )

        draw_text("Snake Color (RGB)", 195)

        pygame.draw.rect(
            screen,
            tuple(settings["snake_color"]),
            (490, 210, 60, 110)
        )

        sliders = []

        for i in range(3):

            y = 220 + i * 40

            value = settings["snake_color"][i]

            label = small_font.render(
                f"{color_names[i]}: {value}",
                True, WHITE
            )

            screen.blit(label, (45, y))

            slider = pygame.Rect(
                140, y, 300, 20
            )

            pygame.draw.rect(
                screen, GRAY, slider
            )

            knob_x = 140 + int(value / 255 * 300)

            pygame.draw.circle(
                screen, WHITE,
                (knob_x, y + 10), 9
            )

            sliders.append(slider)

        save_button = draw_button(
            "Save & Back", 150, 365, 300, 40
        )

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.MOUSEBUTTONDOWN:

                if grid_button.collidepoint(event.pos):
                    settings["grid"] = not settings["grid"]

                elif sound_button.collidepoint(event.pos):
                    settings["sound"] = not settings["sound"]

                elif save_button.collidepoint(event.pos):
                    save_settings()
                    return True

            if (
                event.type == pygame.MOUSEBUTTONDOWN
                or (
                    event.type == pygame.MOUSEMOTION
                    and event.buttons[0]
                )
            ):
                for i, slider in enumerate(sliders):

                    if slider.collidepoint(event.pos):
                        value = int(
                            (event.pos[0] - slider.x)
                            / slider.width * 255
                        )

                        settings["snake_color"][i] = max(
                            0, min(255, value)
                        )

        pygame.display.flip()
        clock.tick(60)


# Game Over screen
def show_game_over(username, score, level, best):

    while True:
        screen.fill(BLACK)

        draw_text(
            "GAME OVER", 55, RED, title_font
        )

        draw_text(f"Player: {username}", 115)
        draw_text(f"Final Score: {score}", 160)
        draw_text(f"Level Reached: {level}", 200)
        draw_text(f"Personal Best: {best}", 240, GREEN)

        retry = draw_button(
            "Retry", 200, 290, 200, 40
        )

        menu = draw_button(
            "Main Menu", 200, 345, 200, 40
        )

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return "quit"

            if event.type == pygame.MOUSEBUTTONDOWN:

                if retry.collidepoint(event.pos):
                    return "retry"

                if menu.collidepoint(event.pos):
                    return "menu"

        pygame.display.flip()
        clock.tick(60)


# Start game and handle retry
def start_game(username):

    while True:
        result = run_game(username, settings)

        if result is None:
            return False

        score, level, best = result

        action = show_game_over(
            username, score, level, best
        )

        if action == "quit":
            return False

        if action == "menu":
            return True

        # Retry starts another game


# Main Menu
def main():
    username = ""
    running = True
    message = ""

    while running:
        screen.fill(BLACK)

        draw_text(
            "SNAKE GAME", 45, GREEN, title_font
        )

        draw_text("Enter username:", 100)

        pygame.draw.rect(
            screen, WHITE,
            (150, 125, 300, 40), 2
        )

        name_text = font.render(
            username, True, WHITE
        )

        screen.blit(name_text, (160, 132))

        play = draw_button(
            "Play", 200, 180, 200, 40
        )

        leaderboard = draw_button(
            "Leaderboard", 200, 230, 200, 40
        )

        settings_button = draw_button(
            "Settings", 200, 280, 200, 40
        )

        quit_button = draw_button(
            "Quit", 200, 330, 200, 40
        )

        draw_text(
            message, 395, RED, small_font
        )

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:

                if event.key == pygame.K_BACKSPACE:
                    username = username[:-1]

                elif event.key == pygame.K_RETURN:

                    if username.strip():
                        running = start_game(
                            username.strip()
                        )

                    else:
                        message = "Enter your username!"

                elif (
                    event.unicode.isprintable()
                    and len(username) < 20
                ):
                    username += event.unicode
                    message = ""

            elif event.type == pygame.MOUSEBUTTONDOWN:

                if play.collidepoint(event.pos):

                    if username.strip():
                        running = start_game(
                            username.strip()
                        )

                    else:
                        message = "Enter your username!"

                elif leaderboard.collidepoint(event.pos):
                    running = show_leaderboard()

                elif settings_button.collidepoint(event.pos):
                    running = show_settings()

                elif quit_button.collidepoint(event.pos):
                    running = False

            if not running:
                break

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
