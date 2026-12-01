from cmu_graphics import *
from room import Room
from player import Player
from camera import Camera
from room_data import ROOMS, DOOR_LINKS, START_COL, START_ROW
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, BACKGROUND_COLOR,
    JUMP_KEYS, TILE, COYOTE_FRAMES,
    ATTACK_KEYS, MAX_MASKS, PLAYER_WIDTH, PLAYER_HEIGHT, BOSS_PROJECTILE_DAMAGE,
    PLAYER_DAMAGE, HIT_STOP_FRAMES, WALL_HITS,
    SHAKE_FRAMES, SHAKE_STRENGTH, HURT_STOP_FRAMES,
    DASH_KEYS, UNLOCK_ALL_KEY, RUN_SPEED, AIR_JUMPS,
    ABILITY_MESSAGES, PICKUP_FREEZE_FRAMES, MESSAGE_FRAMES,
)
from enemies import makeEnemy, ENEMY_TYPES
from collision import Box, boxesOverlap
from ui import drawHud, drawBossBar
from boss import Boss



def onAppStart(app):
    ENEMY_TYPES['b'] = Boss
    app.title = 'THE SUNKEN CHOIR'
    app.stepsPerSecond = 60
    app.worldState = set()
    app.abilities = set()
    app.stepCount = 0
    app.message = ''
    app.messageTimer = 0
    app.camera = Camera()
    app.checkpoint = ('grotto', START_COL, START_ROW)
    respawn(app)

def loadEnemies(app):
    """Build fresh enemies from the current room's spawn markers."""
    app.enemies = []
    for char, col, row in app.room.enemySpawns:
        enemy = makeEnemy(char, col, row)
        app.enemies.append(enemy)

def respawn(app):
    """Return to the active lantern with full masks and fresh enemies."""
    roomName, col, row = app.checkpoint
    app.room = Room(ROOMS[roomName], roomName, app.worldState)
    x = col * TILE + (TILE - PLAYER_WIDTH) / 2
    y = (row + 1) * TILE - PLAYER_HEIGHT
    app.player = Player(x, y, app.abilities)
    app.player.onGround = True
    app.player.airJumpsLeft = AIR_JUMPS
    app.player.coyoteTimer = COYOTE_FRAMES

    loadEnemies(app)

    app.hitStopTimer = 0
    app.camera.snapTo(app.player, app.room)

def redrawAll(app):
    drawRect(0, 0, app.width, app.height, fill=BACKGROUND_COLOR)
    app.room.draw(app.camera)
    for lantern in app.room.lanterns:
        isLit = app.checkpoint == (app.room.name, lantern.col, lantern.row)
        lantern.draw(app.camera, isLit)

    for lever in app.room.levers:
        lever.draw(app.camera)
    
    for pickup in app.room.pickups:
        if pickup.ability not in app.abilities:
            pickup.draw(app.camera, app.stepCount)

    for enemy in app.enemies:
        enemy.draw(app.camera, app.stepCount)

    app.player.draw(app.camera, app.stepCount)
    drawHud(app)

    for enemy in app.enemies:
        if isinstance(enemy, Boss) and enemy.isAlive():
            drawBossBar(enemy)
            break

def enterRoom(app, roomName, doorLetter):
    """Place the player just inside the destination door."""
    app.room = Room(ROOMS[roomName], roomName, app.worldState)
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
    player.dashTimer = 0
    player.canDash = True
    player.airJumpsLeft = AIR_JUMPS
    player.vx = player.inputDirection * RUN_SPEED
    player.coyoteTimer = COYOTE_FRAMES

    player.safeX, player.safeY = player.x, player.y
    app.camera.snapTo(player, app.room)


def onStep(app):
    app.stepCount += 1
    if app.messageTimer > 0:
        app.messageTimer -= 1

    if app.hitStopTimer > 0:
        app.hitStopTimer -= 1
        return
    
    if app.room.gateSlideTimer > 0:
        app.room.gateSlideTimer -= 1

    app.enemies = [enemy for enemy in app.enemies if enemy.isAlive()]

    slash = app.player.update(app.room)
    for enemy in app.enemies:
        enemy.update(app.room, app.player)

    updateAttack(app, slash)
    checkContact(app)
    if not checkSpikes(app):
        updateSafeGround(app)

    if app.player.isDead():
        respawn(app)
        return

    checkLanterns(app)
    checkPickups(app)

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
    if key == UNLOCK_ALL_KEY:
        app.abilities.add('dash')
        app.abilities.add('doubleJump')
    elif key in JUMP_KEYS:
        app.player.pressJump()
    elif key in ATTACK_KEYS:
        app.player.startAttack()
    elif key in DASH_KEYS:
        app.player.startDash()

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

    room = app.room
    for lever in room.levers:
        if not lever.isPulled and boxesOverlap(slash, lever):
            lever.isPulled = True
            app.worldState.add('gate-' + room.name)
            room.openGates()
            app.hitStopTimer = HIT_STOP_FRAMES

    if 'wall' not in player.alreadyHit and room.slashHitsWall(slash):
        player.alreadyHit.add('wall')
        room.wallHits += 1
        strength = SHAKE_STRENGTH / 2
        if room.wallHits == WALL_HITS:
            room.breakWall()
            app.worldState.add('wall-' + room.name)
            strength = SHAKE_STRENGTH
        app.camera.shake(SHAKE_FRAMES, strength)
        app.hitStopTimer = HIT_STOP_FRAMES

def showMessage(app, text):
    app.message = text
    app.messageTimer = MESSAGE_FRAMES

def checkPickups(app):
    for pickup in app.room.pickups:
        if pickup.ability in app.abilities:
            continue
        
        if boxesOverlap(app.player, pickup):
            app.abilities.add(pickup.ability)
            showMessage(app, ABILITY_MESSAGES[pickup.ability])
            app.hitStopTimer = PICKUP_FREEZE_FRAMES
            return

def checkLanterns(app):
    """Activate and heal once when touching a different lantern."""
    for lantern in app.room.lanterns:
        location = (app.room.name, lantern.col, lantern.row)
        if location != app.checkpoint and boxesOverlap(app.player, lantern):
            app.checkpoint = location
            app.player.masks = MAX_MASKS
            return


def checkSpikes(app):
    if not app.room.overlapsSpike(app.player):
        return False
    app.player.hitBySpike()
    app.camera.snapTo(app.player, app.room)
    app.camera.shake(SHAKE_FRAMES, SHAKE_STRENGTH)
    app.hitStopTimer = HURT_STOP_FRAMES
    return True


def updateSafeGround(app):
    player = app.player
    if player.onGround:
        margin = Box(player.x - TILE, player.y,
                     player.width + 2 * TILE, player.height)
        if not app.room.overlapsSpike(margin):
            player.safeX, player.safeY = player.x, player.y


def checkContact(app):
    """Apply contact damage from the first living enemy that hurts the player."""
    player = app.player

    if app.room.overlapsSpike(player):
        return

    for enemy in app.enemies:
        if not enemy.isAlive():
            continue
        shot = None
        if isinstance(enemy, Boss):
            shot = enemy.touchingProjectile(player)
        if shot is not None:
            damage = BOSS_PROJECTILE_DAMAGE
            sourceX = shot.x + shot.width / 2
        elif enemy.contactDamage > 0 and boxesOverlap(player, enemy):
            damage = enemy.contactDamage
            sourceX = enemy.x + enemy.width / 2
        else:
            continue

        if player.takeDamage(damage, sourceX):
            if shot is not None:
                enemy.projectiles.remove(shot)
            app.camera.shake(SHAKE_FRAMES, SHAKE_STRENGTH)
            app.hitStopTimer = HURT_STOP_FRAMES
            return


runApp(width = SCREEN_WIDTH, height = SCREEN_HEIGHT)


