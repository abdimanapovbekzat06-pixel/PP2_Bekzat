import pygame
from player import Player


def main():
    pygame.init()
    screen = pygame.display.set_mode((680, 280))
    pygame.display.set_caption("Music Player")
    font = pygame.font.Font(None, 35)
    small = pygame.font.Font(None, 26)
    fps = pygame.time.Clock()
    player = Player()
    controls = {
        pygame.K_p: player.play,
        pygame.K_s: player.stop,
        pygame.K_n: lambda: player.move(1),
        pygame.K_b: lambda: player.move(-1),
    }
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    running = False
                elif event.key in controls:
                    controls[event.key]()

        position = player.position()
        screen.fill("#18253a")
        track = player.current
        title = f"{player.index + 1}/{len(player.tracks)}  {track.name}" if track else "No tracks"
        screen.blit(font.render(title, True, "white"), (24, 40))
        elapsed = f"{position // 60:02d}:{position % 60:02d}"
        screen.blit(font.render(elapsed, True, "#8fd4f8"), (24, 100))
        screen.blit(small.render(player.status, True, "white"), (24, 155))
        hint = "P Play    S Stop    N Next    B Previous    Q Quit"
        screen.blit(small.render(hint, True, "#c6d6ed"), (24, 220))
        pygame.display.flip()
        fps.tick(30)

    pygame.quit()


if __name__ == "__main__":
    main()
