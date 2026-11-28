from cmu_graphics import *
from room import Room
from player import Player
from camera import Camera
from room_data import ROOMS, DOOR_LINKS
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, BACKGROUND_COLOR,
    JUMP_KEYS, TILE, COYOTE_FRAMES,
    ATTACK_KEYS, DUMMY_HEIGHT,
    PLAYER_DAMAGE, HIT_STOP_FRAMES,
    SHAKE_FRAMES, SHAKE_STRENGTH, HURT_STOP_FRAMES,

)
from enemies import makeEnemy
from collision import boxesOverlap
from ui import drawHud



def onAppStart(app):
    app.title = 'THE SUNKEN CHOIR'
    app.stepsPerSecond = 60
    app.camera = Camera()
    respawn(app)

def loadEnemies(app):
    """Build fresh enemies from the current room's spawn markers."""
    app.enemies = []
    for char, col, row in app.room.enemySpawns:
        enemy = makeEnemy(char, col, row)
        app.enemies.append(enemy)

def respawn(app):
    """Restart in the grotto with full masks and a fresh dummy."""
    app.room = Room(ROOMS['grotto'], 'grotto')
    app.player = Player(96, 760)

    loadEnemies(app)

    app.hitStopTimer = 0
    app.camera.snapTo(app.player, app.room)

def redrawAll(app):
    drawRect(0, 0, app.width, app.height, fill=BACKGROUND_COLOR)
    app.room.draw(app.camera)

    for enemy in app.enemies:
        enemy.draw(app.camera)

    app.player.draw(app.camera)
    drawHud(app)

def enterRoom(app, roomName, doorLetter):
    """Place the player just inside the destination door."""
    app.room = Room(ROOMS[roomName], roomName)
    loadEnemies(app)
    col, row = app.room.doors[doorLetter]
    player = app.player

    if col == 0:
        player.x = TILE
    else:
        # all doors are on side walls, so this door is on the right.
        player.x = col * TILE - player.width
    
    player.y = (row + 1) * TILE - player.height
    player.vy = 0
    player.onGround = True
    player.coyoteTimer = COYOTE_FRAMES

    app.camera.snapTo(player, app.room)


def onStep(app):
    if app.hitStopTimer > 0:
        app.hitStopTimer -= 1
        return
    
    app.enemies = [enemy for enemy in app.enemies if enemy.isAlive()]

    slash = app.player.update(app.room)
    for enemy in app.enemies:
        enemy.update(app.room, app.player)

    updateAttack(app, slash)
    checkContact(app)

    if app.player.isDead():
        respawn(app)
        return

    if app.hitStopTimer > 0:
        return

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
    elif key in ATTACK_KEYS:
        app.player.startAttack()

def updateAttack(app, slash):
    """Apply damage once per enemy during each swing."""
    if slash is None:
        return

    player = app.player
    playerCenterX = player.x + player.width / 2

    for enemy in app.enemies:
        if enemy not in player.alreadyHit and boxesOverlap(slash, enemy):
            enemy.takeHit(PLAYER_DAMAGE, playerCenterX)
            player.alreadyHit.add(enemy)
            app.hitStopTimer = HIT_STOP_FRAMES

def checkContact(app):
    """Apply contact damage from the first living enemy that hurts the player."""
    player = app.player

    for enemy in app.enemies:
        if enemy.isAlive() and enemy.contactDamage > 0 and boxesOverlap(player, enemy):
            enemyCenterX = enemy.x + enemy.width / 2
            if player.takeDamage(enemy.contactDamage, enemyCenterX):
                app.camera.shake(SHAKE_FRAMES, SHAKE_STRENGTH)
                app.hitStopTimer = HURT_STOP_FRAMES
                return
    

runApp(width = SCREEN_WIDTH, height = SCREEN_HEIGHT)


