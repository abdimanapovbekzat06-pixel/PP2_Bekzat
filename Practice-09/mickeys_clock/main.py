import pygame
from clock import draw_clock

def main():
    pygame.init()
    screen = pygame.display.set_mode((480, 520))
    pygame.display.set_caption("Glove Clock")
    font = pygame.font.Font(None, 48)
    fps = pygame.time.Clock()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        draw_clock(screen, font)
        pygame.display.flip()
        fps.tick(30)
    pygame.quit()

if __name__ == "__main__":
    main()
