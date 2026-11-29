import math
from datetime import datetime
from pathlib import Path

import pygame


WIDTH = 1000
HEIGHT = 660
TOOLBAR_HEIGHT = 100

WHITE = (255, 255, 255)
BLACK = (25, 28, 35)
COLORS = [
    BLACK, (230, 60, 70), (245, 145, 40), (240, 195, 40),
    (45, 160, 90), (45, 110, 225), (150, 80, 210), WHITE,
]
SIZES = (2, 5, 10)
TOOLS = [
    "Pencil", "Line", "Rectangle", "Circle", "Eraser", "Square",
    "Right triangle", "Equilateral", "Rhombus", "Fill", "Text",
]


def draw_stroke(surface, color, start, end, size):
    pygame.draw.line(surface, color, start, end, size)
    pygame.draw.circle(surface, color, start, size // 2)
    pygame.draw.circle(surface, color, end, size // 2)


def draw_shape(surface, tool, color, start, end, size):
    x, y = start
    end_x, end_y = end
    dx, dy = end_x - x, end_y - y

    if tool == "Line":
        draw_stroke(surface, color, start, end, size)
        return

    if tool == "Circle":
        radius = round((dx ** 2 + dy ** 2) ** 0.5)
        if radius > 0:
            pygame.draw.circle(surface, color, start, radius, size)
        return


    if tool == "Square":
        side = max(abs(dx), abs(dy))
        end_x = x + (side if dx >= 0 else -side)
        end_y = y + (side if dy >= 0 else -side)

    if tool == "Equilateral":
        side = abs(dx)
        if side > 0:
            altitude = round(side * 3 ** 0.5 / 2)
            tip_y = y + (altitude if dy >= 0 else -altitude)
            points = [(x, y), (end_x, y), ((x + end_x) // 2, tip_y)]
            pygame.draw.polygon(surface, color, points, size)
        return

    left, right = sorted((x, end_x))
    top, bottom = sorted((y, end_y))
    if left == right or top == bottom:
        return

    if tool == "Right triangle":
        points = [(x, y), (x, end_y), (end_x, end_y)]
        pygame.draw.polygon(surface, color, points, size)
    elif tool == "Rhombus":
        mid_x = (left + right) // 2
        mid_y = (top + bottom) // 2
        points = [(mid_x, top), (right, mid_y), (mid_x, bottom), (left, mid_y)]
        pygame.draw.polygon(surface, color, points, size)
    else:
        rect = pygame.Rect(left, top, right - left, bottom - top)
        pygame.draw.rect(surface, color, rect, size)


def flood_fill(surface, start, color):
    original = surface.get_at(start)
    replacement = pygame.Color(*color)
    if original == replacement:
        return

    width, height = surface.get_size()
    pending = [start]
    surface.set_at(start, replacement)

    while pending:
        x, y = pending.pop()
        neighbors = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]

        for nx, ny in neighbors:
            if 0 <= nx < width and 0 <= ny < height:
                point = (nx, ny)
                if surface.get_at(point) == original:
                    surface.set_at(point, replacement)
                    pending.append(point)


def save_canvas(canvas):
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")
    path = Path(__file__).resolve().with_name(f"paint_{timestamp}.png")
    pygame.image.save(canvas, str(path))
    return path.name


def canvas_point(position):
    x, y = position
    return x, y - TOOLBAR_HEIGHT


def draw_button(screen, font, label, rect, active):
    background = (35, 75, 145) if active else (210, 220, 235)
    pygame.draw.rect(screen, background, rect, border_radius=5)
    text = font.render(label, True, WHITE if active else BLACK)
    screen.blit(text, text.get_rect(center=rect.center))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Practice 10 Paint")
    clock = pygame.time.Clock()

    canvas = pygame.Surface((WIDTH, HEIGHT - TOOLBAR_HEIGHT)).convert()
    canvas.fill(WHITE)

    ui_font = pygame.font.SysFont("segoeui", 15)
    text_font = pygame.font.SysFont("arial", 26)
    pygame.key.stop_text_input()

    tool_buttons = {}
    x = 10
    for name in TOOLS:
        button_width = ui_font.size(name)[0] + 20
        tool_buttons[name] = pygame.Rect(x, 10, button_width, 30)
        x += button_width + 5

    color_buttons = {
        color: pygame.Rect(10 + i * 31, 51, 25, 24)
        for i, color in enumerate(COLORS)
    }
    size_buttons = {
        size: pygame.Rect(270 + i * 68, 50, 62, 26)
        for i, size in enumerate(SIZES)
    }

    tool = "Pencil"
    color = BLACK
    size = SIZES[0]
    start = None
    previous = None
    text_pos = None
    typed = ""
    status = ""
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_s and event.mod & pygame.KMOD_CTRL:
                    try:
                        status = f"Saved {save_canvas(canvas)}"
                    except (OSError, pygame.error) as error:
                        status = f"Save failed: {error}"

                elif event.key == pygame.K_d and event.mod & pygame.KMOD_CTRL:
                    canvas.fill(WHITE)
                    start = None
                    text_pos = None
                    typed = ""
                    pygame.key.stop_text_input()

                elif text_pos is not None:
                    if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_ESCAPE):
                        if event.key != pygame.K_ESCAPE and typed:
                            canvas.blit(text_font.render(typed, True, text_color), text_pos)
                        text_pos = None
                        typed = ""
                        pygame.key.stop_text_input()
                    elif event.key == pygame.K_BACKSPACE:
                        typed = typed[:-1]

                elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    size = SIZES[event.key - pygame.K_1]

            elif event.type == pygame.TEXTINPUT and text_pos is not None:
                typed += event.text

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if event.pos[1] < TOOLBAR_HEIGHT:
                    for name, rect in tool_buttons.items():
                        if rect.collidepoint(event.pos):
                            tool = name
                            if tool != "Text" and text_pos is not None:
                                text_pos = None
                                typed = ""
                                pygame.key.stop_text_input()

                    for option, rect in color_buttons.items():
                        if rect.collidepoint(event.pos):
                            color = option

                    for option, rect in size_buttons.items():
                        if rect.collidepoint(event.pos):
                            size = option

                    continue

                point = canvas_point(event.pos)
                if tool == "Fill":
                    flood_fill(canvas, point, color)
                elif tool == "Text":
                    text_pos = point
                    text_color = color
                    typed = ""
                    pygame.key.set_text_input_rect(pygame.Rect(*event.pos, 1, 26))
                    pygame.key.start_text_input()
                else:
                    start = previous = point
                    stroke_tool = tool
                    stroke_size = size
                    stroke_color = WHITE if tool == "Eraser" else color
                    if tool in ("Pencil", "Eraser"):
                        draw_stroke(canvas, stroke_color, point, point, stroke_size)

            elif event.type == pygame.MOUSEMOTION and start is not None:
                if stroke_tool in ("Pencil", "Eraser"):
                    point = canvas_point(event.pos)
                    draw_stroke(canvas, stroke_color, previous, point, stroke_size)
                    previous = point

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and start is not None:
                point = canvas_point(event.pos)
                if stroke_tool in ("Pencil", "Eraser"):
                    draw_stroke(canvas, stroke_color, previous, point, stroke_size)
                else:
                    draw_shape(canvas, stroke_tool, stroke_color, start, point, stroke_size)
                start = None

            elif event.type == pygame.WINDOWFOCUSLOST:
                start = None

        preview = canvas
        if start is not None and stroke_tool not in ("Pencil", "Eraser"):
            preview = canvas.copy()
            point = canvas_point(pygame.mouse.get_pos())
            draw_shape(preview, stroke_tool, stroke_color, start, point, stroke_size)
        elif text_pos is not None:
            preview = canvas.copy()
            if typed:
                preview.blit(text_font.render(typed, True, text_color), text_pos)
            caret_x = text_pos[0] + text_font.size(typed)[0]
            caret_y = text_pos[1]
            pygame.draw.line(preview, BLACK, (caret_x, caret_y), (caret_x, caret_y + 25))

        screen.fill((235, 240, 248))
        screen.blit(preview, (0, TOOLBAR_HEIGHT))

        for name, rect in tool_buttons.items():
            draw_button(screen, ui_font, name, rect, name == tool)

        for option, rect in color_buttons.items():
            pygame.draw.rect(screen, option, rect, border_radius=4)
            border = 3 if option == color else 1
            pygame.draw.rect(screen, BLACK, rect, border, border_radius=4)

        for option, rect in size_buttons.items():
            draw_button(screen, ui_font, f"{option} px", rect, option == size)

        hint = "1 / 2 / 3: size    Ctrl+S: save    Text: Enter / Esc"
        screen.blit(ui_font.render(hint, True, BLACK), (485, 54))
        if status:
            screen.blit(ui_font.render(status, True, BLACK), (10, 80))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()