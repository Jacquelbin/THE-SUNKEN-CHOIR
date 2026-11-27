from math import ceil
from constants import TILE

def moveAndCollideY(body, room, dy):
    """changing body.y changing player's position"""
    body.y += dy

    """check player actually is at the left and right most pixels"""
    left = body.x
    right = ceil(body.x + body.width) - 1

    if dy > 0:
        feet = body.y + body.height
        if room.isSolidAt(left, feet) or room.isSolidAt(right, feet):
            tileTop = (feet // TILE) * TILE
            body.y = tileTop - body.height
            body.vy = 0
            return 'floor'
    
    elif dy < 0:
        head = body.y
        if room.isSolidAt(left, head) or room.isSolidAt(right, head):
            """On a ceiling hit, align the player's head with the bottom edge of the tile."""
            tileBottom = (head // TILE + 1) * TILE
            body.y = tileBottom
            body.vy = 0
            return 'ceiling'
    
    return None

def moveAndCollideX(body, room, dx):
    body.x += dx

    """Check the top and bottom pixels inside the player's height."""
    top = body.y
    bottom = ceil(body.y + body.height) - 1

    if dx > 0:
        right = body.x + body.width
        if room.isSolidAt(right, top) or room.isSolidAt(right, bottom):
            tileLeft = (right // TILE) * TILE
            body.x = tileLeft - body.width
            body.vx = 0
            return True

    elif dx < 0:
        left = body.x
        if room.isSolidAt(left, top) or room.isSolidAt(left, bottom):
            tileRight = (left // TILE + 1) * TILE
            body.x = tileRight
            body.vx = 0
            return True

    return False



class Box:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
    
def boxesOverlap(a, b):
    """Return True when the rectangles share some area."""
    separated = (
        a.x + a.width <= b.x
        or b.x + b.width <= a.x
        or a.y + a.height <= b.y
        or b.y + b.height <= a.y
    )
    return not separated
    