from cmu_graphics import drawRect
from constants import TILE, SOLID, ROCK_COLOR, SCREEN_WIDTH, SCREEN_HEIGHT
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
        for row in range(self.rows):
            for col in range(self.cols):
                tile = self.layout[row][col]
                if tile.isupper(): 
                    """Since A is the only possible letter"""
                    self.doors[tile] = (col, row)
    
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
        """check boundaries first,"""
        """avoid negative numbers leads to the other side of the room."""
        """Return the tile character, treating out-of-bounds tiles as solid."""
        """说白了就是边界线"""
        if col < 0 or col >= self.cols or row < 0 or row >= self.rows:
            return SOLID
        return self.layout[row][col]

    def isSolidAt(self, x, y):
        """replace the pixel position with the block's row and col #'s."""
        col = int(x // TILE)
        row = int(y // TILE)
        return self.tileAt(col, row) == SOLID

    """say tileAt(42, 42), it asks is the position (42, 42) on the screen"""
    """hitting a rock? because 42 // 32 = 1, it will use tileAt(1, 1), read '.' """
    """which is not equal to SOLID, and hence returns FALSE."""
    """32 was because of the number of '#' in the room_data."""

    def doorAt(self, x, y):
        """Return the door letter at a world pixel, or None."""
        """为啥都是col x row y? 一行虽然是横着排的，但你要换到另一行，得往上或往下走"""
        
        col = int(x // TILE)
        row = int(y // TILE)

        tile = self.tileAt(col, row)

        if tile in self.doors:
            return tile
        return None




