from cmu_graphics import drawRect, drawImage, drawLine
from collision import Box, boxesOverlap
from mechanisms import Lantern, Lever, AbilityPickup
from constants import LANTERN, SPIKE, SPIKE_IMAGE, SPIKE_INSET
from constants import TILE, SOLID, ROCK_COLOR, SCREEN_WIDTH, SCREEN_HEIGHT, DOOR_CHARS, ENEMY_CHARS
from constants import AIR, BREAKABLE, GATE, LEVER, SOLID_TILES, CRACK_COLOR, GATE_COLOR, GATE_SLIDE_FRAMES
from math import ceil
from constants import PICKUP_CHARS
from merchant import Merchant
from constants import MERCHANT_MARKER, EDGE_IMAGES
from constants import (
    LAUNCHER_DIRECTIONS, LAUNCHER_IMAGES, CRUMBLE, CRUMBLE_IMAGES,
    CRUMBLE_DELAY, CRUMBLE_RETURN,
)
from traps import Launcher
from room_data import DOOR_REQUIREMENTS

class Room:
    def __init__(self, layout, name, worldState):
        """Give this visit its own mutable copy of the map."""
        self.tiles = []
        for rowString in layout:
            self.tiles.append(list(rowString))
        self.rows = len(self.tiles)
        self.cols = len(self.tiles[0])
        self.pixelWidth = self.cols * TILE
        self.pixelHeight = self.rows * TILE
        self.name = name

        self.levers = []
        self.gateTiles = []
        self.wallTiles = []
        self.wallHits = 0
        self.gateSlideTimer = 0
        gateOpen = 'gate-' + name in worldState
        wallBroken = 'wall-' + name in worldState
        self.lanterns = []
        self.merchant = None
        self.pickups = []
        self.spikes = []
        self.doors = {}
        self.enemySpawns = []
        # Traps added after submission by Claude.
        self.launchers = []
        self.crumbleTiles = set()
        self.crumbleTimers = {}     # (col, row) -> [state, steps left]
        # A room can have several spawns with the same enemy marker.

        for row in range(self.rows):
            for col in range(self.cols):
                tile = self.tiles[row][col]
                if tile in DOOR_CHARS:
                    self.doors[tile] = (col, row)
                elif tile in ENEMY_CHARS:
                    self.enemySpawns.append((tile, col, row))
                elif tile == LEVER:
                    self.levers.append(Lever(col, row, gateOpen))
                elif tile == GATE:
                    self.gateTiles.append((col, row))
                    if gateOpen:
                        self.tiles[row][col] = AIR
                elif tile == BREAKABLE:
                    if wallBroken:
                        self.tiles[row][col] = AIR
                    else:
                        self.wallTiles.append((col, row))
                elif tile in PICKUP_CHARS:
                    ability = PICKUP_CHARS[tile]
                    self.pickups.append(AbilityPickup(col, row, ability))
                elif tile == MERCHANT_MARKER:
                    self.merchant = Merchant(col, row)
                    self.tiles[row][col] = AIR
                elif tile == LANTERN:
                    self.lanterns.append(Lantern(col, row))
                elif tile in LAUNCHER_DIRECTIONS:
                    self.launchers.append(Launcher(col, row, tile))
                elif tile == CRUMBLE:
                    self.crumbleTiles.add((col, row))

                elif tile == SPIKE:
                    self.spikes.append(Box(col * TILE + SPIKE_INSET,
                                           row * TILE + TILE / 2,
                                           TILE - 2 * SPIKE_INSET, TILE / 2))

        # Doors that open only after an event (Act II, added by Claude).
        for (roomName, letter), requirement in DOOR_REQUIREMENTS.items():
            if roomName == name and requirement not in worldState:
                self.setDoorLocked(letter, True)

    
    def draw(self, camera):
        """Draw the visible part of the mutable map."""
        firstCol = max(0, int(camera.x // TILE))
        firstRow = max(0, int(camera.y // TILE))
        

        # The end row and column are exclusive.
        endCol = min(self.cols, ceil((camera.x + SCREEN_WIDTH) / TILE))
        endRow = min(self.rows, ceil((camera.y + SCREEN_HEIGHT) / TILE))

        for row in range(firstRow, endRow):
            for col in range(firstCol, endCol):
                tile = self.tiles[row][col]
                screenX = col * TILE - camera.x
                screenY = row * TILE - camera.y
                if tile == SOLID:
                    above = self.tileAt(col, row - 1)
                    if above not in SOLID_TILES:
                        pattern = (col * 5 + row * 3) % 7
                        if pattern == 0:
                            imagePath = EDGE_IMAGES[1]
                        elif pattern == 3:
                            imagePath = EDGE_IMAGES[2]
                        else:
                            imagePath = EDGE_IMAGES[0]
                            
                        drawImage(imagePath, screenX, screenY)
                    else:
                        drawRect(screenX, screenY, TILE, TILE, fill=ROCK_COLOR)
                elif tile == GATE:
                    self.drawBars(screenX, screenY, 0)
                elif tile == BREAKABLE:
                    drawRect(screenX, screenY, TILE, TILE, fill=ROCK_COLOR)
                    drawLine(screenX + 9, screenY + 3, screenX + 17, screenY + 14,
                             fill=CRACK_COLOR, lineWidth=2)
                    drawLine(screenX + 17, screenY + 14, screenX + 12, screenY + 24,
                             fill=CRACK_COLOR, lineWidth=2)
                elif tile == SPIKE:
                    drawImage(SPIKE_IMAGE, screenX, screenY)
                elif tile in LAUNCHER_DIRECTIONS:
                    drawImage(LAUNCHER_IMAGES[tile], screenX, screenY)
                elif tile == CRUMBLE:
                    self.drawCrumble(col, row, screenX, screenY)

        if self.gateSlideTimer > 0:
            shift = TILE * (1 - self.gateSlideTimer / GATE_SLIDE_FRAMES)
            for col, row in self.gateTiles:
                if firstCol <= col < endCol and firstRow <= row < endRow:
                    self.drawBars(col * TILE - camera.x, row * TILE - camera.y, shift)

    def drawCrumble(self, col, row, x, y):
        """Draw a crumbling slab, cracked and shaking once it's triggered."""
        timer = self.crumbleTimers.get((col, row))
        if timer is None:
            drawImage(CRUMBLE_IMAGES[0], x, y)
        else:
            shake = 1 if (timer[1] // 2) % 2 == 0 else -1
            drawImage(CRUMBLE_IMAGES[1], x + shake, y)

    def crumbleRun(self, col, row):
        """Return every crumbling tile in the same row that touches this one."""
        run = [(col, row)]
        for step in (-1, 1):
            c = col + step
            while (c, row) in self.crumbleTiles:
                run.append((c, row))
                c += step
        return run

    def updateCrumbles(self, player):
        """Shake slabs the player stands on, drop them, and bring them back.

        Returns the (col, row) of every tile that fell this step.
        """
        fallen = []
        if player.onGround:
            feetRow = int((player.y + player.height) // TILE)
            for x in (player.x, player.x + player.width - 1):
                key = (int(x // TILE), feetRow)
                if key in self.crumbleTiles and key not in self.crumbleTimers:
                    for tile in self.crumbleRun(*key):
                        self.crumbleTimers[tile] = ['shake', CRUMBLE_DELAY]

        for (col, row), timer in list(self.crumbleTimers.items()):
            timer[1] -= 1
            if timer[1] > 0:
                continue
            if timer[0] == 'shake':
                self.tiles[row][col] = AIR
                self.crumbleTimers[(col, row)] = ['gone', CRUMBLE_RETURN]
                fallen.append((col, row))
            else:
                tileBox = Box(col * TILE, row * TILE, TILE, TILE)
                if boxesOverlap(tileBox, player):
                    timer[1] = 1    # wait until the player moves away
                else:
                    self.tiles[row][col] = CRUMBLE
                    del self.crumbleTimers[(col, row)]
        return fallen

    def setDoorLocked(self, letter, locked):
        col, bottomRow = self.doors[letter]
        tile = GATE if locked else letter
        self.tiles[bottomRow][col] = tile
        self.tiles[bottomRow - 1][col] = tile

    def drawBars(self, x, y, shift):
        """Retract the bars behind the left edge of their tile."""
        for offset in (5, 14, 23):
            left = max(0, offset - shift)
            right = offset + 4 - shift
            if right > left:
                drawRect(x + left, y, right - left, TILE, fill=GATE_COLOR)

    def openGates(self):
        for col, row in self.gateTiles:
            self.tiles[row][col] = AIR
        self.gateSlideTimer = GATE_SLIDE_FRAMES

    def slashHitsWall(self, slash):
        for col, row in self.wallTiles:
            if boxesOverlap(slash, Box(col * TILE, row * TILE, TILE, TILE)):
                return True
        return False

    def breakWall(self):
        for col, row in self.wallTiles:
            self.tiles[row][col] = AIR
        self.wallTiles = []

    def overlapsSpike(self, body):
        for spike in self.spikes:
            if boxesOverlap(body, spike):
                return True
        return False

    def tileAt(self, col, row):
        """Return the tile character, treating out-of-bounds tiles as solid."""
        # Treat positions outside the room as solid walls.
        if col < 0 or col >= self.cols or row < 0 or row >= self.rows:
            return SOLID
        return self.tiles[row][col]

    def isSolidAt(self, x, y):
        """replace the pixel position with the block's row and col #'s."""
        col = int(x // TILE)
        row = int(y // TILE)
        return self.tileAt(col, row) in SOLID_TILES

    # Written by me; indentation fixed by the Kiro assistant (Claude Sonnet 4.5)
    def doorAt(self, x, y):
        """Return the door letter at a world pixel, or None."""
                
        col = int(x // TILE)
        row = int(y // TILE)

        tile = self.tileAt(col, row)

        if tile in self.doors:
            return tile
        return None




