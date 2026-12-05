import pygame
from persistence import load_leaderboard, save_settings

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (55, 65, 75)
LIGHT_GRAY = (90, 100, 110)
DARK = (30, 35, 45)


class Button:
    def __init__(self, x, y, width, height, text):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text

    def draw(self, screen):
        mouse = pygame.mouse.get_pos()

        color = GRAY

        if self.rect.collidepoint(mouse):
            color = LIGHT_GRAY

        pygame.draw.rect(
            screen, color, self.rect, border_radius=8
        )

        font = pygame.font.SysFont("Verdana", 22)
        text = font.render(self.text, True, WHITE)

        screen.blit(
            text, text.get_rect(center=self.rect.center)
        )

    def clicked(self, event):
        return (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        )


def main_menu(screen):
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Verdana", 38, bold=True)

    buttons = [
        Button(80, 180, 240, 50, "Play"),
        Button(80, 250, 240, 50, "Leaderboard"),
        Button(80, 320, 240, 50, "Settings"),
        Button(80, 390, 240, 50, "Quit")
    ]

    while True:
        screen.fill(DARK)

        title = font.render("RACER GAME", True, WHITE)
        screen.blit(title, title.get_rect(center=(200, 100)))

        for button in buttons:
            button.draw(screen)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "Quit"

            for button in buttons:
                if button.clicked(event):
                    return button.text

        pygame.display.update()
        clock.tick(60)


def username_screen(screen):
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Verdana", 24)

    username = ""

    input_rect = pygame.Rect(50, 220, 300, 50)

    start = Button(80, 310, 240, 50, "Start")
    back = Button(80, 380, 240, 50, "Back")

    while True:
        screen.fill(DARK)

        title = font.render("Enter your name", True, WHITE)
        screen.blit(title, title.get_rect(center=(200, 150)))

        pygame.draw.rect(screen, WHITE, input_rect, 2)

        name_text = font.render(username, True, WHITE)
        screen.blit(name_text, (60, 230))

        start.draw(screen)
        back.draw(screen)

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return None

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_BACKSPACE:
                    username = username[:-1]

                elif event.key == pygame.K_RETURN:
                    if username.strip():
                        return username.strip()

                elif len(username) < 15:
                    if event.unicode.isprintable():
                        username += event.unicode

            if start.clicked(event) and username.strip():
                return username.strip()

            if back.clicked(event):
                return None

        pygame.display.update()
        clock.tick(60)


def game_over_screen(screen, result):
    clock = pygame.time.Clock()

    font = pygame.font.SysFont("Verdana", 38, bold=True)
    small_font = pygame.font.SysFont("Verdana", 24)

    retry = Button(80, 350, 240, 50, "Retry")
    menu = Button(80, 420, 240, 50, "Main Menu")

    while True:
        screen.fill(DARK)

        if result["finished"]:
            title = font.render("FINISH!", True, (0, 255, 0))
        else:
            title = font.render("GAME OVER", True, (255, 0, 0))

        screen.blit(title, title.get_rect(center=(200, 100)))

        lines = [
            f"Score: {result['score']}",
            f"Distance: {result['distance']} m",
            f"Coins: {result['coins']}"
        ]

        for i, line in enumerate(lines):
            text = small_font.render(line, True, WHITE)
            screen.blit(
                text,
                text.get_rect(center=(200, 180 + i * 45))
            )

        retry.draw(screen)
        menu.draw(screen)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "Quit"

            if retry.clicked(event):
                return "Retry"

            if menu.clicked(event):
                return "Main Menu"

        pygame.display.update()
        clock.tick(60)

def leaderboard_screen(screen):
    clock = pygame.time.Clock()

    font = pygame.font.SysFont("Verdana", 30, bold=True)
    small_font = pygame.font.SysFont("Verdana", 14)

    leaderboard = load_leaderboard()

    back = Button(80, 520, 240, 50, "Back")

    while True:
        screen.fill(DARK)

        title = font.render("LEADERBOARD", True, WHITE)
        screen.blit(title, title.get_rect(center=(200, 60)))

        headers = ["#", "Name", "Score", "Distance"]
        positions = [15, 45, 220, 300]

        for i, header in enumerate(headers):
            text = small_font.render(header, True, WHITE)
            screen.blit(text, (positions[i], 120))

        for i, player in enumerate(leaderboard[:10]):
            values = [
                str(i + 1),
                player["name"],
                str(player["score"]),
                str(player["distance"]) + " m"
            ]

            for j, value in enumerate(values):
                text = small_font.render(value, True, WHITE)
                screen.blit(text, (positions[j], 160 + i * 32))

        if not leaderboard:
            text = small_font.render("No records yet", True, WHITE)
            screen.blit(text, text.get_rect(center=(200, 250)))

        back.draw(screen)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "Quit"

            if back.clicked(event):
                return "Back"

        pygame.display.update()
        clock.tick(60)


def settings_screen(screen, settings):
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Verdana", 38, bold=True)

    colors = ["blue", "red", "green"]
    difficulties = ["Easy", "Normal", "Hard"]

    sound = Button(50, 170, 300, 50, "")
    car = Button(50, 250, 300, 50, "")
    difficulty = Button(50, 330, 300, 50, "")
    back = Button(80, 450, 240, 50, "Back")

    while True:
        screen.fill(DARK)

        title = font.render("SETTINGS", True, WHITE)
        screen.blit(title, title.get_rect(center=(200, 80)))

        sound.text = "Sound: " + (
            "ON" if settings["sound"] else "OFF"
        )

        car.text = "Car Color: " + settings["car_color"].capitalize()

        difficulty.text = "Difficulty: " + settings["difficulty"]

        for button in [sound, car, difficulty, back]:
            button.draw(screen)

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                save_settings(settings)
                return "Quit"

            if sound.clicked(event):
                settings["sound"] = not settings["sound"]

            if car.clicked(event):
                index = colors.index(settings["car_color"])
                settings["car_color"] = colors[(index + 1) % 3]

            if difficulty.clicked(event):
                index = difficulties.index(settings["difficulty"])
                settings["difficulty"] = difficulties[(index + 1) % 3]

            if back.clicked(event):
                save_settings(settings)
                return "Back"

        pygame.display.update()
        clock.tick(60)