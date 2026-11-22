from pathlib import Path

import pygame

MUSIC = Path(__file__).parent / "music"


class Player:
    def __init__(self):
        self.tracks = sorted(
            path for path in MUSIC.rglob("*")
            if path.is_file() and path.suffix.lower() in {".wav", ".mp3", ".ogg"}
        )
        self.index = 0
        self.available = pygame.mixer.get_init() is not None
        self.status = "Ready" if self.tracks else "Add WAV, MP3 or OGG files to music/"
        if not self.available:
            self.status = "Audio device unavailable"

    @property
    def current(self):
        return self.tracks[self.index] if self.tracks else None

    def play(self):
        if not self.available or self.current is None:
            return
        try:
            pygame.mixer.music.load(str(self.current))
            pygame.mixer.music.play()
            self.status = "Playing"
        except pygame.error as error:
            self.status = f"Playback error: {error}"

    def stop(self):
        if self.available and self.current is not None:
            pygame.mixer.music.stop()
            self.status = "Stopped"

    def move(self, direction):
        if self.tracks:
            self.index = (self.index + direction) % len(self.tracks)
            self.play()

    def position(self):
        if not self.available:
            return 0
        milliseconds = pygame.mixer.music.get_pos()
        if milliseconds < 0 and self.status == "Playing":
            self.status = "Finished"
        return max(0, milliseconds // 1000)
