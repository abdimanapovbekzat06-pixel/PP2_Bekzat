RADIUS = 25
STEP = 20


def move_ball(position, direction, bounds):
    x, y = position
    dx, dy = direction
    width, height = bounds
    next_x = x + dx * STEP
    next_y = y + dy * STEP
    # The entire circle must fit inside the window.
    if RADIUS <= next_x <= width - RADIUS and RADIUS <= next_y <= height - RADIUS:
        return next_x, next_y
    return position
