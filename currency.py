from math import hypot
from random import uniform

from cmu_graphics import drawImage
from collision import Box, moveAndCollideX, moveAndCollideY
from constants import (
    GRAVITY, MAX_FALL_SPEED, STOP_FRICTION, STOP_THRESHOLD,
    NOTE_IMAGE, NOTE_SIZE, NOTE_POP_SPEED, NOTE_POP_FRAMES,
    NOTE_MAGNET_RANGE, NOTE_MAGNET_SPEED,
)


class Note(Box):
    def __init__(self, centerX, centerY):
        """Spawn a note centered on the enemy or broken wall."""
        x = centerX - NOTE_SIZE / 2
        y = centerY - NOTE_SIZE / 2
        super().__init__(x, y, NOTE_SIZE, NOTE_SIZE)

        self.vx = uniform(-NOTE_POP_SPEED, NOTE_POP_SPEED)
        self.vy = -uniform(NOTE_POP_SPEED / 2, NOTE_POP_SPEED)
        self.popTimer = NOTE_POP_FRAMES

    def update(self, room, player):
        """Pop outward, then fall or move toward a nearby player."""
        dx = (player.x + player.width / 2) - (self.x + self.width / 2)
        dy = (player.y + player.height / 2) - (self.y + self.height / 2)
        distance = hypot(dx, dy)

        if self.popTimer == 0 and distance <= NOTE_MAGNET_RANGE:
            if distance > 0:
                speed = min(NOTE_MAGNET_SPEED, distance)
                self.x += dx / distance * speed
                self.y += dy / distance * speed
            return

        self.popTimer = max(0, self.popTimer - 1)
        self.vy = min(self.vy + GRAVITY, MAX_FALL_SPEED)
        moveAndCollideX(self, room, self.vx)
        hit = moveAndCollideY(self, room, self.vy)

        if hit == 'floor':
            self.vx *= STOP_FRICTION
            if abs(self.vx) < STOP_THRESHOLD:
                self.vx = 0

    def draw(self, camera):
        drawImage(NOTE_IMAGE, self.x - camera.x, self.y - camera.y)
    