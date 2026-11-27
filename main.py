from cmu_graphics import *
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, BACKGROUND_COLOR
from room import Room
from player import Player
from constants import JUMP_KEYS
from camera import Camera
from room_data import ROOMS, DOOR_LINKS
from constants import TILE, COYOTE_FRAMES



def onAppStart(app):
    app.title = 'THE SUNKEN CHOIR'
    app.room = Room(ROOMS['grotto'], 'grotto')
    app.stepsPerSecond = 60
    app.player = Player(96, 760)

    app.camera = Camera()
    app.camera.snapTo(app.player, app.room)

  #temporary test: left top wall, room's 'air', position outside the room
    #print(app.room.isSolidAt(5, 5))
    #print(app.room.isSolidAt(TILE * 1.5, TILE * 1.5))
    #print(app.room.isSolidAt(-10, 0))

    

def redrawAll(app):
    drawRect(0, 0, app.width, app.height, fill = BACKGROUND_COLOR)
    app.room.draw(app.camera)
    app.player.draw(app.camera)

def enterRoom(app, roomName, doorLetter):
    """Place the player just inside the destination door."""
    app.room = Room(ROOMS[roomName], roomName)
    col, row = app.room.doors[doorLetter]
    player = app.player

    if col == 0:
        player.x = TILE
    else:
        player.x = col * TILE - player.width
    
    player.y = (row + 1) * TILE - player.height
    player.vy = 0
    player.onGround = True
    player.coyoteTimer = COYOTE_FRAMES

    app.camera.snapTo(player, app.room)


def onStep(app):
    app.player.update(app.room)

    centerX = app.player.x + app.player.width / 2
    centerY = app.player.y + app.player.height / 2
    doorLetter = app.room.doorAt(centerX, centerY)

    if doorLetter is not None:
        roomName, targetDoor = DOOR_LINKS[(app.room.name, doorLetter)]
        enterRoom(app, roomName, targetDoor)
    else:
        app.camera.follow(app.player, app.room)

def onKeyHold(app, keys):
    leftHeld = 'left' in keys or 'a' in keys
    rightHeld = 'right' in keys or 'd' in keys

    if leftHeld and not rightHeld:
        app.player.inputDirection = -1
    elif rightHeld and not leftHeld:
        app.player.inputDirection = 1
    else:
        app.player.inputDirection = 0


def onKeyRelease(app, key):
    if key in ('left', 'right', 'a', 'd'):
        app.player.inputDirection = 0
    elif key in JUMP_KEYS:
        app.player.releaseJump()

def onKeyPress(app, key):
    if key in JUMP_KEYS:
        app.player.pressJump()

runApp(width = SCREEN_WIDTH, height = SCREEN_HEIGHT)


