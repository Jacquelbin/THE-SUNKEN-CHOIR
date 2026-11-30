from cmu_graphics import drawCircle, drawPolygon, drawRect, drawLine
from constants import TILE, LANTERN_COLOR, LANTERN_POST_COLOR, LEVER_COLOR, GATE_COLOR
from math import sin
from constants import PICKUP_SIZE, PICKUP_COLOR, PICKUP_BOB


class Lantern:
    """A checkpoint with a tile-sized touch area."""

    def __init__(self, col, row):
        self.col = col
        self.row = row
        self.x = col * TILE
        self.y = row * TILE
        self.width = TILE
        self.height = TILE

    def draw(self, camera, isLit):
        centerX = self.x + TILE / 2 - camera.x
        bottom = self.y + TILE - camera.y
        flameY = bottom - 22

        fill = None
        border = LANTERN_POST_COLOR
        if isLit:
            drawCircle(centerX, flameY, 23, fill=LANTERN_COLOR, opacity=24)
            fill = LANTERN_COLOR
            border = LANTERN_COLOR

        drawRect(centerX - 2, bottom - 17, 4, 17, fill=LANTERN_POST_COLOR)
        drawPolygon(centerX, flameY - 9, centerX + 5, flameY,
                    centerX, flameY + 6, centerX - 5, flameY,
                    fill=fill, border=border)


class Lever:
    """A floor switch with a tile-sized slash target."""

    def __init__(self, col, row, isPulled):
        self.col = col
        self.row = row
        self.x = col * TILE
        self.y = row * TILE
        self.width = TILE
        self.height = TILE
        self.isPulled = isPulled

    def draw(self, camera):
        x = self.x + TILE / 2 - camera.x
        y = self.y + TILE - camera.y
        handleX = x + 9 if self.isPulled else x - 9
        drawLine(x, y - 4, handleX, y - 21, fill=GATE_COLOR, lineWidth=4)
        drawCircle(handleX, y - 21, 4, fill=LEVER_COLOR)
        drawRect(x - 9, y - 6, 18, 6, fill=GATE_COLOR)

class AbilityPickup:
    def __init__(self, col, row, ability):
        self.ability = ability
        self.x = col * TILE
        self.y = row * TILE
        self.width = TILE
        self.height = TILE
    
    def draw(self, camera, stepCount):
        """Bob the diamond while keeping its touch area fixed."""
        x = self.x + TILE / 2 - camera.x
        y = self.y + TILE / 2 - camera.y
        y += sin(stepCount * 0.08) * PICKUP_BOB

        r = PICKUP_SIZE / 2
        drawCircle(x, y, r + 6, fill = PICKUP_COLOR, opacity = 25)
        drawPolygon(x, y - r, x + r, y, x, y + r, x - r, y,
                    fill = PICKUP_COLOR)
