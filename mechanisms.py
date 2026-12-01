from cmu_graphics import drawImage, drawCircle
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
        x = self.x + TILE / 2 - camera.x
        bottom = self.y + TILE - camera.y

        if isLit:
            path = 'images/objects/lantern_lit.png'
            drawCircle(x, bottom - 22, 23, fill = LANTERN_COLOR, opacity = 24)
        else:
            path = 'images/objects/lantern_unlit.png'
        
        drawImage(path, x, bottom, align = 'bottom')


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
        bottom = self.y + TILE - camera.y
        
        if self.isPulled:
            path = 'images/objects/lever_pulled.png'
        else:
            path = 'images/objects/lever_up.png'
        
        drawImage(path, x, bottom, align = 'bottom')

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

        path = f'images/objects/pickup_{self.ability}.png'
        drawCircle(x, y, PICKUP_SIZE / 2 + 6, fill = PICKUP_COLOR, opacity = 25)
        drawImage(path, x, y, align = 'center')
