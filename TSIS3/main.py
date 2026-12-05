import pygame
from ui import (
    main_menu,
    username_screen,
    game_over_screen,
    leaderboard_screen,
    settings_screen
)
from persistence import load_settings, save_score

pygame.init()

screen = pygame.display.set_mode((400, 600))
pygame.display.set_caption("TSIS 3 Racer")

from racer import run_game

settings = load_settings()

while True:
    choice = main_menu(screen)

    if choice == "Quit":
        break

    elif choice == "Play":
        username = username_screen(screen)

        if username:
            while True:
                result = run_game(screen, username, settings)

                if result is None:
                    choice = "Quit"
                    break

                save_score(
                    username,
                    result["score"],
                    result["distance"]
                )

                action = game_over_screen(screen, result)

                if action == "Quit":
                    choice = "Quit"
                    break

                if action == "Main Menu":
                    break

            if choice == "Quit":
                break

    elif choice == "Leaderboard":
        if leaderboard_screen(screen) == "Quit":
            break

    elif choice == "Settings":
        if settings_screen(screen, settings) == "Quit":
            break

pygame.quit()