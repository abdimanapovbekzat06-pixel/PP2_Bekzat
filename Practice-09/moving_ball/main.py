import pygame
from ball import RADIUS, move_ball

SIZE = (650, 490)
DIRECTIONS = {
    pygame.K_UP: (0, -1),
    pygame.K_DOWN: (0, 1),
    pygame.K_LEFT: (-1, 0),
    pygame.K_RIGHT: (1, 0),
}


def main():
    pygame.init()
    screen = pygame.display.set_mode(SIZE)
    pygame.display.set_caption("Moving Ball")
    position = SIZE[0] // 2, SIZE[1] // 2
    fps = pygame.time.Clock()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key in DIRECTIONS:
                position = move_ball(position, DIRECTIONS[event.key], SIZE)
        screen.fill("white")
        pygame.draw.circle(screen, "red", position, RADIUS)
        pygame.display.flip()
        fps.tick(60)
    pygame.quit()


if __name__ == "__main__":
    main()
