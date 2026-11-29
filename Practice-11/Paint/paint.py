import math
from datetime import datetime
from pathlib import Path

import pygame


# Window dimensions and toolbar height
WIDTH = 1000
HEIGHT = 660
TOOLBAR_HEIGHT = 100

# Available colors
WHITE = (255, 255, 255)
BLACK = (25, 28, 35)

COLORS = [
    BLACK, (230, 60, 70), (245, 145, 40), (240, 195, 40),
    (45, 160, 90), (45, 110, 225), (150, 80, 210), WHITE,
]

# Available brush sizes
SIZES = (2, 5, 10)

# Available drawing tools
TOOLS = [
    "Pencil", "Line", "Rectangle", "Circle", "Eraser", "Square",
    "Right triangle", "Equilateral", "Rhombus", "Fill", "Text",
]


# Draw a smooth stroke between two points
def draw_stroke(surface, color, start, end, size):

    pygame.draw.line(surface, color, start, end, size)

    # Draw circles at both ends to make the stroke smoother
    pygame.draw.circle(surface, color, start, size // 2)
    pygame.draw.circle(surface, color, end, size // 2)


# Draw a shape using the selected tool
def draw_shape(surface, tool, color, start, end, size):

    # Get the starting and ending coordinates
    x, y = start
    end_x, end_y = end

    # Calculate horizontal and vertical distances
    dx, dy = end_x - x, end_y - y

    # Draw a straight line
    if tool == "Line":
        draw_stroke(surface, color, start, end, size)
        return

    # Draw a circle
    if tool == "Circle":

        # Calculate the radius using the Pythagorean theorem
        radius = round((dx ** 2 + dy ** 2) ** 0.5)

        if radius > 0:
            pygame.draw.circle(surface, color, start, radius, size)

        return

    # PRACTICE 11: Draw a square
    if tool == "Square":

        # Use the larger distance as the side length
        side = max(abs(dx), abs(dy))

        # Make the width and height equal
        end_x = x + (side if dx >= 0 else -side)
        end_y = y + (side if dy >= 0 else -side)

    # PRACTICE 11: Draw an equilateral triangle
    if tool == "Equilateral":

        # Calculate the length of the triangle side
        side = abs(dx)

        if side > 0:

            # Calculate the height: side * sqrt(3) / 2
            altitude = round(side * 3 ** 0.5 / 2)

            # Determine the direction of the triangle
            tip_y = y + (altitude if dy >= 0 else -altitude)

            # Calculate the three vertices
            points = [
                (x, y),
                (end_x, y),
                ((x + end_x) // 2, tip_y)
            ]

            # Draw the triangle with the selected brush size
            pygame.draw.polygon(surface, color, points, size)

        return

    # Sort coordinates to allow drawing in any direction
    left, right = sorted((x, end_x))
    top, bottom = sorted((y, end_y))

    # Prevent drawing shapes with zero width or height
    if left == right or top == bottom:
        return

    # PRACTICE 11: Draw a right triangle
    if tool == "Right triangle":

        # Define three vertices forming a 90-degree angle
        points = [
            (x, y),
            (x, end_y),
            (end_x, end_y)
        ]

        pygame.draw.polygon(surface, color, points, size)

    # PRACTICE 11: Draw a rhombus
    elif tool == "Rhombus":

        # Calculate the center coordinates
        mid_x = (left + right) // 2
        mid_y = (top + bottom) // 2

        # Calculate the four vertices of the rhombus
        points = [
            (mid_x, top),
            (right, mid_y),
            (mid_x, bottom),
            (left, mid_y)
        ]

        pygame.draw.polygon(surface, color, points, size)

    # Draw a rectangle or square
    else:

        # Create a rectangle using its position and dimensions
        rect = pygame.Rect(
            left, top, right - left, bottom - top
        )

        pygame.draw.rect(surface, color, rect, size)


# Fill a connected area with the selected color
def flood_fill(surface, start, color):

    # Get the original and replacement colors
    original = surface.get_at(start)
    replacement = pygame.Color(*color)

    # Stop if both colors are the same
    if original == replacement:
        return

    width, height = surface.get_size()

    # Stack of pixels that need to be processed
    pending = [start]

    surface.set_at(start, replacement)

    # Process pixels until the stack becomes empty
    while pending:

        x, y = pending.pop()

        # Get four neighboring pixels
        neighbors = [
            (x - 1, y),
            (x + 1, y),
            (x, y - 1),
            (x, y + 1)
        ]

        for nx, ny in neighbors:

            # Check if the pixel is inside the canvas
            if 0 <= nx < width and 0 <= ny < height:

                point = (nx, ny)

                # Replace pixels with the original color
                if surface.get_at(point) == original:

                    surface.set_at(point, replacement)
                    pending.append(point)


# Save the current drawing as a PNG image
def save_canvas(canvas):

    # Generate a unique filename using the current date and time
    timestamp = datetime.now().strftime(
        "%Y-%m-%d_%H-%M-%S_%f"
    )

    # Save the image in the same folder as the Python file
    path = Path(__file__).resolve().with_name(
        f"paint_{timestamp}.png"
    )

    pygame.image.save(canvas, str(path))

    return path.name


# Convert screen coordinates into canvas coordinates
def canvas_point(position):

    x, y = position

    # Remove the toolbar height from the mouse position
    return x, y - TOOLBAR_HEIGHT


# Draw a toolbar button
def draw_button(screen, font, label, rect, active):

    # Highlight the currently selected button
    background = (35, 75, 145) if active else (210, 220, 235)

    pygame.draw.rect(
        screen, background, rect, border_radius=5
    )

    # Render the button label
    text = font.render(
        label, True, WHITE if active else BLACK
    )

    # Center the text inside the button
    screen.blit(text, text.get_rect(center=rect.center))


# Main function
def main():

    # Initialize Pygame
    pygame.init()

    # Create the application window
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Practice 11 Paint")

    clock = pygame.time.Clock()

    # Create a separate surface for the drawing canvas
    canvas = pygame.Surface(
        (WIDTH, HEIGHT - TOOLBAR_HEIGHT)
    ).convert()

    canvas.fill(WHITE)

    # Create fonts for the interface and text tool
    ui_font = pygame.font.SysFont("segoeui", 15)
    text_font = pygame.font.SysFont("arial", 26)

    # Disable text input until the Text tool is selected
    pygame.key.stop_text_input()

    # Create buttons for all drawing tools
    tool_buttons = {}

    x = 10

    for name in TOOLS:

        # Calculate button width based on its label
        button_width = ui_font.size(name)[0] + 20

        tool_buttons[name] = pygame.Rect(
            x, 10, button_width, 30
        )

        x += button_width + 5

    # Create color selection buttons
    color_buttons = {
        color: pygame.Rect(10 + i * 31, 51, 25, 24)
        for i, color in enumerate(COLORS)
    }

    # Create brush size selection buttons
    size_buttons = {
        size: pygame.Rect(270 + i * 68, 50, 62, 26)
        for i, size in enumerate(SIZES)
    }

    # Default drawing settings
    tool = "Pencil"
    color = BLACK
    size = SIZES[0]

    # Variables used during drawing
    start = None
    previous = None

    # Variables used by the Text tool
    text_pos = None
    typed = ""

    # Status message
    status = ""

    running = True

    # Main application loop
    while running:

        # Process all Pygame events
        for event in pygame.event.get():

            # Close the application
            if event.type == pygame.QUIT:
                running = False

            # Handle keyboard events
            elif event.type == pygame.KEYDOWN:

                # Ctrl + S: Save the current drawing
                if event.key == pygame.K_s and event.mod & pygame.KMOD_CTRL:

                    try:
                        status = f"Saved {save_canvas(canvas)}"

                    except (OSError, pygame.error) as error:
                        status = f"Save failed: {error}"

                # Ctrl + D: Clear the canvas
                elif event.key == pygame.K_d and event.mod & pygame.KMOD_CTRL:

                    canvas.fill(WHITE)

                    # Reset drawing and text variables
                    start = None
                    text_pos = None
                    typed = ""

                    pygame.key.stop_text_input()

                # Handle keyboard input for the Text tool
                elif text_pos is not None:

                    if event.key in (
                        pygame.K_RETURN,
                        pygame.K_KP_ENTER,
                        pygame.K_ESCAPE
                    ):

                        # Enter saves the text, Escape cancels it
                        if event.key != pygame.K_ESCAPE and typed:

                            canvas.blit(
                                text_font.render(
                                    typed, True, text_color
                                ),
                                text_pos
                            )

                        # Reset text input
                        text_pos = None
                        typed = ""

                        pygame.key.stop_text_input()

                    # Remove the last character
                    elif event.key == pygame.K_BACKSPACE:
                        typed = typed[:-1]

                # Change brush size using keys 1, 2 and 3
                elif event.key in (
                    pygame.K_1,
                    pygame.K_2,
                    pygame.K_3
                ):

                    size = SIZES[event.key - pygame.K_1]

            # Add typed characters to the text string
            elif event.type == pygame.TEXTINPUT and text_pos is not None:

                typed += event.text

            # Handle the left mouse button
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

                # Check if the user clicked on the toolbar
                if event.pos[1] < TOOLBAR_HEIGHT:

                    # Select a drawing tool
                    for name, rect in tool_buttons.items():

                        if rect.collidepoint(event.pos):

                            tool = name

                            # Cancel text input when switching tools
                            if tool != "Text" and text_pos is not None:

                                text_pos = None
                                typed = ""

                                pygame.key.stop_text_input()

                    # Select a color
                    for option, rect in color_buttons.items():

                        if rect.collidepoint(event.pos):
                            color = option

                    # Select a brush size
                    for option, rect in size_buttons.items():

                        if rect.collidepoint(event.pos):
                            size = option

                    # Do not draw when clicking the toolbar
                    continue

                # Convert mouse position to canvas coordinates
                point = canvas_point(event.pos)

                # Fill the selected area
                if tool == "Fill":

                    flood_fill(canvas, point, color)

                # Start entering text
                elif tool == "Text":

                    text_pos = point
                    text_color = color
                    typed = ""

                    pygame.key.set_text_input_rect(
                        pygame.Rect(*event.pos, 1, 26)
                    )

                    pygame.key.start_text_input()

                # Start drawing a stroke or shape
                else:

                    start = previous = point

                    # Store the selected drawing settings
                    stroke_tool = tool
                    stroke_size = size

                    # The eraser draws using the background color
                    stroke_color = WHITE if tool == "Eraser" else color

                    # Draw the first point
                    if tool in ("Pencil", "Eraser"):

                        draw_stroke(
                            canvas,
                            stroke_color,
                            point,
                            point,
                            stroke_size
                        )

            # Handle mouse movement while drawing
            elif event.type == pygame.MOUSEMOTION and start is not None:

                # Draw continuously with Pencil or Eraser
                if stroke_tool in ("Pencil", "Eraser"):

                    point = canvas_point(event.pos)

                    draw_stroke(
                        canvas,
                        stroke_color,
                        previous,
                        point,
                        stroke_size
                    )

                    # Update the previous mouse position
                    previous = point

            # Finish drawing when the mouse button is released
            elif (
                event.type == pygame.MOUSEBUTTONUP
                and event.button == 1
                and start is not None
            ):

                point = canvas_point(event.pos)

                # Finish the pencil or eraser stroke
                if stroke_tool in ("Pencil", "Eraser"):

                    draw_stroke(
                        canvas,
                        stroke_color,
                        previous,
                        point,
                        stroke_size
                    )

                # Save the final shape on the canvas
                else:

                    draw_shape(
                        canvas,
                        stroke_tool,
                        stroke_color,
                        start,
                        point,
                        stroke_size
                    )

                # Reset the drawing state
                start = None

            # Cancel drawing if the window loses focus
            elif event.type == pygame.WINDOWFOCUSLOST:

                start = None

        # Use the original canvas as the default preview
        preview = canvas

        # Show a temporary shape while dragging the mouse
        if start is not None and stroke_tool not in ("Pencil", "Eraser"):

            # Copy the canvas to avoid saving temporary shapes
            preview = canvas.copy()

            point = canvas_point(pygame.mouse.get_pos())

            draw_shape(
                preview,
                stroke_tool,
                stroke_color,
                start,
                point,
                stroke_size
            )

        # Show a preview of the entered text
        elif text_pos is not None:

            preview = canvas.copy()

            if typed:

                preview.blit(
                    text_font.render(
                        typed, True, text_color
                    ),
                    text_pos
                )

            # Calculate the text cursor position
            caret_x = text_pos[0] + text_font.size(typed)[0]
            caret_y = text_pos[1]

            # Draw the text cursor
            pygame.draw.line(
                preview,
                BLACK,
                (caret_x, caret_y),
                (caret_x, caret_y + 25)
            )

        # Draw the application background
        screen.fill((235, 240, 248))

        # Display the canvas below the toolbar
        screen.blit(preview, (0, TOOLBAR_HEIGHT))

        # Draw all tool buttons
        for name, rect in tool_buttons.items():

            draw_button(
                screen, ui_font, name, rect, name == tool
            )

        # Draw all available colors
        for option, rect in color_buttons.items():

            pygame.draw.rect(
                screen, option, rect, border_radius=4
            )

            # Highlight the selected color
            border = 3 if option == color else 1

            pygame.draw.rect(
                screen, BLACK, rect, border, border_radius=4
            )

        # Draw brush size buttons
        for option, rect in size_buttons.items():

            draw_button(
                screen,
                ui_font,
                f"{option} px",
                rect,
                option == size
            )

        # Display keyboard shortcuts
        hint = "1 / 2 / 3: size    Ctrl+S: save    Text: Enter / Esc"

        screen.blit(
            ui_font.render(hint, True, BLACK),
            (485, 54)
        )

        # Display the current status message
        if status:

            screen.blit(
                ui_font.render(status, True, BLACK),
                (10, 80)
            )

        # Update the application window
        pygame.display.flip()

        # Limit the application to 60 FPS
        clock.tick(60)

    # Close Pygame
    pygame.quit()


# Start the application
if __name__ == "__main__":
    main()