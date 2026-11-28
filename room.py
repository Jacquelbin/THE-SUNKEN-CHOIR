from cmu_graphics import drawRect
from constants import TILE, SOLID, ROCK_COLOR, SCREEN_WIDTH, SCREEN_HEIGHT, DOOR_CHARS, ENEMY_CHARS
from math import ceil

class Room:
    def __init__(self, layout, name):
        """store the map imported within the room, hence could be read later in draw()"""
        self.layout = layout
        self.rows = len(layout)
        self.cols = len(layout[0])
        self.pixelWidth = self.cols * TILE
        self.pixelHeight = self.rows * TILE
        self.name = name

        self.doors = {}
        self.enemySpawns = []
        """Why list? cuz grotto has two c's, door uses dict since you only want one A."""

        for row in range(self.rows):
            for col in range(self.cols):
                tile = self.layout[row][col]
                if tile in DOOR_CHARS:
                    self.doors[tile] = (col, row)
                elif tile in ENEMY_CHARS:
                    self.enemySpawns.append((tile, col, row))

    
    def draw(self, camera):
        """Draw every solid tile as a rock square"""
        """Replacing for row for col, since room1 has changed to specific matrix"""
        """In that case no need for bunch of ###'s for expression"""
        #for row in range(self.rows):
            #for col in range(self.cols):
                #if self.layout[row][col] == SOLID:
                    #x = col * TILE
                    #y = row * TILE
                    #drawRect(x, y, TILE, TILE, fill = ROCK_COLOR)
                    #replaced by below
        firstCol = int(camera.x // TILE)
        firstRow = int(camera.y // TILE)
        

        """range() stops before these indices"""
        endCol = min(self.cols, ceil((camera.x + SCREEN_WIDTH) / TILE))
        endRow = min(self.rows, ceil((camera.y + SCREEN_HEIGHT) / TILE))

        for row in range(firstRow, endRow):
            for col in range(firstCol, endCol):
                if self.layout[row][col] == SOLID:
                    screenX = col * TILE - camera.x
                    screenY = row * TILE - camera.y
                    drawRect(screenX, screenY, TILE, TILE, fill = ROCK_COLOR)



    def tileAt(self, col, row):
        """Return the tile character, treating out-of-bounds tiles as solid."""
        """boundary lines anyways"""
        if col < 0 or col >= self.cols or row < 0 or row >= self.rows:
            return SOLID
        return self.layout[row][col]

    def isSolidAt(self, x, y):
        """replace the pixel position with the block's row and col #'s."""
        col = int(x // TILE)
        row = int(y // TILE)
        return self.tileAt(col, row) == SOLID


    def doorAt(self, x, y):
        """Return the door letter at a world pixel, or None."""
                
        col = int(x // TILE)
        row = int(y // TILE)

        tile = self.tileAt(col, row)

        if tile in self.doors:
            return tile
        return None




