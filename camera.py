from constants import SCREEN_WIDTH, SCREEN_HEIGHT, CAMERA_SMOOTHING
from random import uniform

class Camera:
    def __init__(self):
        self.x = 0
        self.y = 0

        self.baseX = 0
        self.baseY = 0
        # Smoothly follow the player with baseX and baseY so screen shake does not affect the next step.
        # Use x and y for the final camera position, including this frame's shake offset.
        self.shakeTimer = 0
        self.shakeDuration = 0
        self.shakeStrength = 0

    def targetFor(self, player, room):
        """Center the view on the middle of the player."""
        targetX = player.x + player.width / 2 - SCREEN_WIDTH / 2
        targetY = player.y + player.height / 2 - SCREEN_HEIGHT / 2

        maxX = max(0, room.pixelWidth - SCREEN_WIDTH)
        maxY = max(0, room.pixelHeight - SCREEN_HEIGHT)

        targetX = min(max(targetX, 0), maxX)
        targetY = min(max(targetY, 0), maxY)
        return targetX, targetY

    def snapTo(self, player, room):
        self.baseX, self.baseY = self.targetFor(player, room)
        self.x, self.y = self.baseX, self.baseY
        self.shakeTimer = 0
    
    def shake(self, frames, strength):
        """Start a shake that fades over the given number of steps."""
        self.shakeTimer = frames
        self.shakeDuration = frames
        self.shakeStrength = strength

    def follow(self, player, room):
        targetX, targetY = self.targetFor(player, room)
        self.baseX += (targetX - self.baseX) * CAMERA_SMOOTHING
        self.baseY += (targetY - self.baseY) * CAMERA_SMOOTHING

        self.x, self.y = self.baseX, self.baseY

        if self.shakeTimer > 0:
            strength = self.shakeStrength * self.shakeTimer / self.shakeDuration
            self.x += uniform(-strength, strength)
            self.y += uniform(-strength, strength)
            self.shakeTimer -= 1

            maxX = max(0, room.pixelWidth - SCREEN_WIDTH)
            maxY = max(0, room.pixelHeight - SCREEN_HEIGHT)
            # A single-screen arena has no scroll range to absorb the shake.
            if maxX > 0:
                self.x = min(max(self.x, 0), maxX)
            if maxY > 0:
                self.y = min(max(self.y, 0), maxY)

