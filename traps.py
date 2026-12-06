# Added after submission by Claude (Anthropic), Dec 6, 2026.
from boss import Projectile
from constants import (
    TILE, LAUNCHER_DIRECTIONS, DART_IMAGES, DART_INTERVAL, DART_SPEED,
    DART_LENGTH, DART_THICKNESS,
)


class Launcher:
    """A wall or ceiling block that fires a dart every DART_INTERVAL steps."""

    def __init__(self, col, row, char):
        self.col = col
        self.row = row
        self.dx, self.dy = LAUNCHER_DIRECTIONS[char]
        # Launchers in the same room fire at different moments.
        self.timer = DART_INTERVAL // 2 + (col * 7 + row * 13) % DART_INTERVAL

    def update(self):
        """Count down; return a new dart when it's time to fire, else None."""
        self.timer -= 1
        if self.timer > 0:
            return None
        self.timer = DART_INTERVAL
        return self.makeDart()

    def makeDart(self):
        """Start the dart just outside the launcher's open face."""
        left = self.col * TILE
        top = self.row * TILE
        path = DART_IMAGES[(self.dx, self.dy)]
        if self.dy == 1:
            x = left + (TILE - DART_THICKNESS) / 2
            return Projectile(x, top + TILE, DART_THICKNESS, DART_LENGTH,
                              0, DART_SPEED, path)
        y = top + (TILE - DART_THICKNESS) / 2
        x = left + TILE if self.dx == 1 else left - DART_LENGTH
        return Projectile(x, y, DART_LENGTH, DART_THICKNESS,
                          self.dx * DART_SPEED, 0, path)

    def centerX(self):
        return (self.col + 0.5) * TILE

    def centerY(self):
        return (self.row + 0.5) * TILE
