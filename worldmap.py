# World map screen. Added after submission by Claude (Anthropic), Dec 10, 2026.
from cmu_graphics import drawRect, drawLabel, drawCircle, drawLine
from room_data import ROOMS, DOOR_LINKS
from constants import (
    TILE, LANTERN, MERCHANT_MARKER, ORGANIST_MARKER, MAP_LAYOUT, ROOM_TITLES,
    MAP_ROOM_COLOR, MAP_CURRENT_COLOR, MAP_LINK_COLOR, MAP_BOSS_COLOR,
    MAP_MERCHANT_COLOR, MESSAGE_COLOR, GOLD_COLOR, OVERLAY_COLOR, TEXT_COLOR,
)

MAP_WIDTH = 900
MAP_HEIGHT = 380


def findMarkers(layout):
    """Every interesting tile in a room layout: (kind, col, row)."""
    markers = []
    for row in range(len(layout)):
        for col in range(len(layout[row])):
            tile = layout[row][col]
            if tile == LANTERN:
                markers.append(('lantern', col, row))
            elif tile == MERCHANT_MARKER:
                markers.append(('merchant', col, row))
            elif tile == 'b':
                markers.append(('boss-defeated', col, row))
            elif tile == ORGANIST_MARKER:
                markers.append(('organist-defeated', col, row))
    return markers


def findDoor(layout, letter):
    for row in range(len(layout) - 1, -1, -1):
        col = layout[row].find(letter)
        if col != -1:
            return col, row
    return None


ROOM_MARKERS = {name: findMarkers(layout) for name, layout in ROOMS.items()}


class MapView:
    """Converts room-tile positions into screen positions on the map."""

    def __init__(self, app):
        right = max(x + w for x, y, w, h in MAP_LAYOUT.values())
        bottom = max(y + h for x, y, w, h in MAP_LAYOUT.values())
        self.scale = min(MAP_WIDTH / right, MAP_HEIGHT / bottom)
        self.left = (app.width - right * self.scale) / 2
        self.top = 110 + (MAP_HEIGHT - bottom * self.scale) / 2

    def box(self, name):
        x, y, w, h = MAP_LAYOUT[name]
        return (self.left + x * self.scale, self.top + y * self.scale,
                w * self.scale, h * self.scale)

    def point(self, name, col, row):
        """Screen position of a tile inside a room's box."""
        left, top, width, height = self.box(name)
        layout = ROOMS[name]
        return (left + (col + 0.5) / len(layout[0]) * width,
                top + (row + 0.5) / len(layout) * height)


def drawWorldMap(app):
    view = MapView(app)
    drawRect(0, 0, app.width, app.height, fill=OVERLAY_COLOR, opacity=80)
    drawLabel('Map', app.width / 2, 50, size=32, bold=True, fill=MESSAGE_COLOR)
    drawLabel('M / Esc to close', app.width / 2, 82, size=14, fill=MESSAGE_COLOR)

    # Links between discovered rooms, drawn first so boxes cover their ends.
    for (roomA, letterA), (roomB, letterB) in DOOR_LINKS.items():
        if roomA < roomB and roomA in app.visited and roomB in app.visited:
            doorA = findDoor(ROOMS[roomA], letterA)
            doorB = findDoor(ROOMS[roomB], letterB)
            if doorA and doorB:
                x1, y1 = view.point(roomA, *doorA)
                x2, y2 = view.point(roomB, *doorB)
                drawLine(x1, y1, x2, y2, fill=MAP_LINK_COLOR, lineWidth=3)

    for name in MAP_LAYOUT:
        if name not in app.visited:
            continue
        left, top, width, height = view.box(name)
        current = name == app.room.name
        drawRect(left + 2, top + 2, width - 4, height - 4,
                 fill=MAP_CURRENT_COLOR if current else MAP_ROOM_COLOR,
                 border=GOLD_COLOR if current else MAP_LINK_COLOR,
                 borderWidth=3 if current else 1)
        drawLabel(ROOM_TITLES[name], left + width / 2, top + 14,
                  size=12, fill=TEXT_COLOR)
        for kind, col, row in ROOM_MARKERS[name]:
            x, y = view.point(name, col, row)
            if kind == 'lantern':
                lit = app.checkpoint == (name, col, row)
                drawCircle(x, y, 5 if lit else 3, fill=GOLD_COLOR)
            elif kind == 'merchant':
                drawCircle(x, y, 4, fill=MAP_MERCHANT_COLOR)
            elif kind not in app.worldState:
                drawRect(x, y, 9, 9, align='center', rotateAngle=45,
                         fill=MAP_BOSS_COLOR)

    # Where the player is.
    player = app.player
    col = (player.x + player.width / 2) / TILE
    row = (player.y + player.height / 2) / TILE
    x, y = view.point(app.room.name, col - 0.5, row - 0.5)
    drawCircle(x, y, 6, fill='white', border=OVERLAY_COLOR, borderWidth=2)

    legendY = app.height - 40
    items = [(GOLD_COLOR, 'Lantern'), (MAP_MERCHANT_COLOR, 'Merchant'),
             (MAP_BOSS_COLOR, 'Boss'), ('white', 'You')]
    for i in range(len(items)):
        color, label = items[i]
        x = app.width / 2 - 240 + i * 130
        drawCircle(x, legendY, 6, fill=color)
        drawLabel(label, x + 14, legendY, align='left', size=14, fill=MESSAGE_COLOR)
