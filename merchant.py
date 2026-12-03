from math import hypot
from cmu_graphics import drawImage, drawLabel
from collision import Box
from constants import (
    TILE, MERCHANT_WIDTH, MERCHANT_HEIGHT, MERCHANT_IMAGE,
    STALL_IMAGE, TALK_RANGE, ANIMATION_TICKS, TEXT_COLOR
)
from sprites import pickFrame

class Merchant(Box):
    def __init__(self, col, row):
        centerX = col * TILE + TILE / 2
        bottom = (row + 1) * TILE
        super().__init__(centerX - MERCHANT_WIDTH / 2,
                         bottom - MERCHANT_HEIGHT,
                         MERCHANT_WIDTH, MERCHANT_HEIGHT)
        self.frames = {}
        for direction in ('l', 'r'):
            self.frames[direction] = [
                f'{MERCHANT_IMAGE}_0_{direction}.png',
                f'{MERCHANT_IMAGE}_1_{direction}.png',
            ]
    
    def isNear(self, player):
        """Check the distance between the player and merchant centers."""
        dx = (player.x + player.width / 2) - (self.x + self.width / 2)
        dy = (player.y + player.height / 2) - (self.y + self.height / 2)
        return hypot(dx, dy) <= TALK_RANGE

    def draw(self, camera, stepCount, player):
        centerX = self.x + self.width / 2
        screenX = centerX - camera.x
        bottom = self.y + self.height - camera.y

        drawImage(STALL_IMAGE, screenX, bottom, align = 'bottom')

        playerCenter = player.x + player.width / 2
        direction = 'r' if playerCenter >= centerX else 'l'
        frame = pickFrame(self.frames[direction], stepCount,
                        ANIMATION_TICKS['idle'])
        drawImage(frame, screenX, bottom, align = 'bottom')

    def drawPrompt(self, camera):
        x = self.x + self.width / 2 - camera.x
        y = self.y - camera.y - 12
        drawLabel('↓ Talk', x, y, size = 14, bold = True, fill = TEXT_COLOR)
    
    # Merchant(Box) is just borrowing the existing x, y, width, height
    # hence don't even need to def update here, plus it's not going anywhere~
    
