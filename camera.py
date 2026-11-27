from constants import SCREEN_WIDTH, SCREEN_HEIGHT, CAMERA_SMOOTHING
"""This is where we achieve the purpose of 'focus moves with player's activity'."""

class Camera:
    def __init__(self):
        self.x = 0
        self.y = 0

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
        self.x, self.y = self.targetFor(player, room)

    def follow(self, player, room):
        targetX, targetY = self.targetFor(player, room)
        self.x += (targetX - self.x) * CAMERA_SMOOTHING
        self.y += (targetY - self.y) * CAMERA_SMOOTHING