from cmu_graphics import *
from room import Room
from player import Player
from camera import Camera
from room_data import ROOMS, DOOR_LINKS, START_COL, START_ROW
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, BACKGROUND_COLOR, MESSAGE_COLOR,
    JUMP_KEYS, TILE, COYOTE_FRAMES,
    ATTACK_KEYS, PLAYER_WIDTH, PLAYER_HEIGHT, BOSS_PROJECTILE_DAMAGE,
    HIT_STOP_FRAMES, WALL_HITS, BOSS_DEFEAT_STOP,
    SHAKE_FRAMES, SHAKE_STRENGTH, HURT_STOP_FRAMES,
    DASH_KEYS, UNLOCK_ALL_KEY, RUN_SPEED, AIR_JUMPS,
    ABILITY_MESSAGES, PICKUP_FREEZE_FRAMES, MESSAGE_FRAMES,
    WALL_CACHE_NOTES, MERCHANT_INTRO, MERCHANT_GREETING,
    TALK_KEYS, ECHO_SCALE, OIL_HEAL, USE_OIL_KEY,
    OVERLAY_COLOR, HITBOX_COLOR, MUSIC_FILE
)
from enemies import makeEnemy, ENEMY_TYPES
from collision import Box, boxesOverlap
from ui import drawHud, drawBossBar, drawDialogue, drawShop, drawControls, drawBackground
from boss import Boss
from currency import Note
from dialogue import Dialogue
from shop import Shop



def onAppStart(app):
    ENEMY_TYPES['b'] = Boss
    app.title = 'THE SUNKEN CHOIR'
    app.noteSound = Sound('note_tick.wav')
    app.music = Sound(MUSIC_FILE)
    app.stepsPerSecond = 60
    startNewGame(app)


def startNewGame(app):
    """Start a fresh run at the grotto lantern."""
    app.worldState = set()
    app.abilities = set()
    app.notes = 0
    app.upgrades = set()
    app.oil = 0
    app.stepCount = 0
    app.playSteps = 0
    app.demoMode = False
    app.invincible = False
    app.showHitboxes = False
    app.message = ''
    app.messageTimer = 0
    app.dialogue = None
    app.shop = None
    app.camera = Camera()
    app.checkpoint = ('grotto', START_COL, START_ROW)
    respawn(app)

def loadEnemies(app):
    """Build fresh enemies from the current room's spawn markers."""
    app.enemies = []
    app.droppedNotes = []
    app.boss = None
    app.arenaLocked = False
    for char, col, row in app.room.enemySpawns:
        if char == 'b' and 'boss-defeated' in app.worldState:
            continue
        enemy = makeEnemy(char, col, row)
        if isinstance(enemy, Boss):
            app.boss = enemy
        app.enemies.append(enemy)

def respawn(app):
    """Return to the active lantern with full masks and fresh enemies."""
    roomName, col, row = app.checkpoint
    app.room = Room(ROOMS[roomName], roomName, app.worldState)
    x = col * TILE + (TILE - PLAYER_WIDTH) / 2
    y = (row + 1) * TILE - PLAYER_HEIGHT
    app.player = Player(x, y, app.abilities, app.upgrades)
    app.player.onGround = True
    app.player.airJumpsLeft = AIR_JUMPS
    app.player.coyoteTimer = COYOTE_FRAMES

    loadEnemies(app)

    app.hitStopTimer = 0
    app.camera.snapTo(app.player, app.room)

def drawHitbox(box, camera):
    """Draw a world-space hitbox as an outline on the screen."""
    drawRect(box.x - camera.x, box.y - camera.y,
            box.width, box.height, fill = None, border = HITBOX_COLOR)

def game_redrawAll(app):
    """Draw the room and its occupants before the HUD and any open menus."""
    drawRect(0, 0, app.width, app.height, fill=BACKGROUND_COLOR)
    drawBackground(app.camera)
    app.room.draw(app.camera)

    merchant = app.room.merchant
    if merchant is not None:
        merchant.draw(app.camera, app.stepCount, app.player)
    for lantern in app.room.lanterns:
        isLit = app.checkpoint == (app.room.name, lantern.col, lantern.row)
        lantern.draw(app.camera, isLit)

    for lever in app.room.levers:
        lever.draw(app.camera)
    
    for pickup in app.room.pickups:
        if pickup.ability not in app.abilities:
            pickup.draw(app.camera, app.stepCount)

    for note in app.droppedNotes:
        note.draw(app.camera)

    for enemy in app.enemies:
        enemy.draw(app.camera, app.stepCount)

    app.player.draw(app.camera, app.stepCount)

    if app.showHitboxes:
        drawHitbox(app.player, app.camera)

        for enemy in app.enemies:
            drawHitbox(enemy, app.camera)
        
        if app.player.currentSlash is not None:
            drawHitbox(app.player.currentSlash, app.camera)

    if (app.dialogue is None and app.shop is None 
        and merchant is not None and merchant.isNear(app.player)):
        merchant.drawPrompt(app.camera)

    drawHud(app)
    if app.demoMode:
        drawLabel('DEMO', app.width - 16, 20,
                align = 'right', size = 14, bold = True, fill = MESSAGE_COLOR)
    if app.boss is not None and app.boss.health > 0:
        drawBossBar(app.boss)

    if app.dialogue is not None:
        drawDialogue(app)
    elif app.shop is not None:
        drawShop(app)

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

def dropNotes(app, centerX, centerY, count):
    """Create one collectible for each note in the reward."""
    if 'echoCharm' in app.upgrades:
        count = int(count * ECHO_SCALE)
    
    for i in range(count):
        app.droppedNotes.append(Note(centerX, centerY))

def removeDeadEnemies(app):
    """Pay each defeated enemy's reward before removing it."""
    survivors = []
    for enemy in app.enemies:
        if enemy.isAlive():
            survivors.append(enemy)
        else:
            centerX = enemy.x + enemy.width / 2
            centerY = enemy.y + enemy.height / 2
            dropNotes(app, centerX, centerY, enemy.noteValue)

    app.enemies = survivors
    
def updateNotes(app):
    """Collect overlapping notes and keep the others in the room."""
    remaining = []
    collected = 0

    for note in app.droppedNotes:
        note.update(app.room, app.player)
        if note.popTimer == 0 and boxesOverlap(note, app.player):
            collected += 1
        else:
            remaining.append(note)

    app.droppedNotes = remaining
    if collected > 0:
        app.notes += collected
        app.noteSound.play(restart=True)

def game_onStep(app):
    """Advance the world one step, respecting dialogue, shop and hit-stop pauses."""
    app.playSteps += 1

    if app.dialogue is not None:
        app.dialogue.update()
        return
    
    if app.shop is not None:
        return

    app.stepCount += 1
    if app.messageTimer > 0:
        app.messageTimer -= 1

    if app.hitStopTimer > 0:
        app.hitStopTimer -= 1
        return
    
    if app.room.gateSlideTimer > 0:
        app.room.gateSlideTimer -= 1

    removeDeadEnemies(app)

    slash = app.player.update(app.room)
    if app.boss and not app.arenaLocked and app.player.x + app.player.width / 2 >= 4 * TILE:
        lockArena(app)
        
    for enemy in app.enemies:
        if enemy is app.boss and not app.arenaLocked:
            continue
        enemy.update(app.room, app.player)

    updateAttack(app, slash)
    updateBossEvents(app)
    checkContact(app)
    if not checkSpikes(app):
        updateSafeGround(app)

    if app.player.isDead():
        respawn(app)
        return

    updateNotes(app)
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

def lockArena(app):
    """Seal the arena entrance when the boss fight begins."""
    app.room.setDoorLocked('C', True)
    app.arenaLocked = True
    showMessage(app, 'The Choirmaster rises')


def updateBossEvents(app):
    """Shake the camera on a roar and open the victory screen after defeat."""
    boss = app.boss
    if boss is None:
        return
    if boss.roared:
        app.camera.shake(2 * SHAKE_FRAMES, 2 * SHAKE_STRENGTH)
        boss.roared = False
    if not boss.isAlive():
        app.worldState.add('boss-defeated')
        app.room.setDoorLocked('C', False)
        app.arenaLocked = False
        app.enemies.remove(boss)
        app.boss = None
        app.music.pause()
        setActiveScreen('victory')


def game_onKeyHold(app, keys):
    if app.dialogue or app.shop is not None:
        return
    leftHeld = 'left' in keys or 'a' in keys
    rightHeld = 'right' in keys or 'd' in keys

    if leftHeld and not rightHeld:
        app.player.inputDirection = -1
    elif rightHeld and not leftHeld:
        app.player.inputDirection = 1
    else:
        app.player.inputDirection = 0


def game_onKeyRelease(app, key):
    if app.dialogue or app.shop is not None:
        return
    if key in ('left', 'right', 'a', 'd'):
        app.player.inputDirection = 0
    elif key in JUMP_KEYS:
        app.player.releaseJump()

def useOil(app):
    """Use one bottle to restore up to two missing masks."""
    player = app.player
    maxMasks = player.maxMasks()

    if app.oil == 0 or player.masks >= maxMasks:
        return
    
    player.masks = min(player.masks + OIL_HEAL, maxMasks)
    app.oil -= 1

def handleDemoKey(app, key):
    """Handle a demo shortcut and report whether it used the key."""
    if key == UNLOCK_ALL_KEY:
        app.abilities.add('dash')
        app.abilities.add('doubleJump')
    elif key == '2':
        app.notes += 500
    
    elif key == '3':
        # make the switch to its inverse status
        # basically replacing if app.state: app.state = False
        # else: app.state = True
        app.invincible = not app.invincible 
        if app.invincible:
            showMessage(app, 'Invincibility on')
        else:
            showMessage(app, 'Invincibility off')
    elif key == '4':
        if app.room.name != 'choirHall':
            enterRoom(app, 'choirHall', 'C')
    elif key == '5':
        if app.room.name != 'choirHall' and 'boss-defeated' not in app.worldState:
            enterRoom(app, 'choirHall', 'C')

        boss = app.boss
        if boss is not None and boss.phase == 1 and boss.health > 0:
            if not app.arenaLocked:
                lockArena(app)
            boss.health = boss.maxHealth // 2
            boss.startPhaseTwo()
    elif key == '6':
        enterRoom(app, 'steps', 'H')
    elif key == '7':
        app.showHitboxes = not app.showHitboxes
    elif key == 'r':
        respawn(app)
    else:
        return False
    
    return True


def game_onKeyPress(app, key):
    """Route each key to the current interaction or gameplay action."""
    if app.dialogue is not None:
        if key in TALK_KEYS and app.dialogue.advance():
            app.dialogue = None
            app.shop = Shop()
        return

    if app.shop is not None:
        if key in ('up', 'w'):
            app.shop.move(-1)
        elif key in ('down', 's'):
            app.shop.move(1)
        elif key == 'enter':
            app.shop.buy(app)
        elif key == 'escape':
            app.shop = None
        return
    
    if key in ('p', 'escape'):
        app.player.inputDirection = 0
        app.music.pause()
        setActiveScreen('pause')
        return

    merchant = app.room.merchant
    if key in TALK_KEYS and merchant is not None and merchant.isNear(app.player):
        if 'met-merchant' in app.worldState:
            lines = MERCHANT_GREETING
        else:
            lines = MERCHANT_INTRO
        
        app.dialogue = Dialogue(lines)
        app.player.inputDirection = 0
        # Remember the first meeting so later visits use the short greeting.
        app.worldState.add('met-merchant')
        return

    if key == '0':
        app.demoMode = not app.demoMode
        if app.demoMode:
            showMessage(app, 'Demo mode on')
        else:
            app.invincible = False
            app.showHitboxes = False
            showMessage(app, 'Demo mode off')
        return
    
    if app.demoMode and handleDemoKey(app, key):
        # say pressing J attack, a normal control
        # returns False here, and hence pass on to the normal onKeyPress
        return
    
    if key == USE_OIL_KEY:
        useOil(app)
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
            if enemy is app.boss and not app.arenaLocked:
                continue
            result = enemy.takeHit(player.damage(), playerCenterX)
            if result is False:
                continue
            player.alreadyHit.add(enemy)
            app.hitStopTimer = HIT_STOP_FRAMES
            if enemy is app.boss and enemy.health == 0:
                app.hitStopTimer = BOSS_DEFEAT_STOP
                app.camera.shake(3 * SHAKE_FRAMES, 2 * SHAKE_STRENGTH)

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
            col, row = room.wallTiles[-1]
            room.breakWall()
            app.worldState.add('wall-' + room.name)
            strength = SHAKE_STRENGTH

            if room.name == 'steps':
                centerX = (col + 0.5) * TILE
                centerY = (row + 0.5) * TILE
                dropNotes(app, centerX, centerY, WALL_CACHE_NOTES)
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
            app.player.masks = app.player.maxMasks()
            return


def checkSpikes(app):
    if app.invincible or not app.room.overlapsSpike(app.player):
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
    if app.invincible:
        return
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

def title_redrawAll(app):
    centerX = app.width / 2
    drawRect(0, 0, app.width, app.height, fill=BACKGROUND_COLOR)

    drawLabel('The Sunken Choir', centerX, 150,
        size=52, bold=True, fill=MESSAGE_COLOR)
    
    if (app.stepCount // 30) % 2 == 0:
        drawLabel('Press Enter to begin', centerX, 235,
                  size=22, fill=MESSAGE_COLOR)
    
    drawControls(centerX, 330)

def title_onStep(app):
    app.stepCount += 1

def title_onKeyPress(app, key):
    if key == 'enter':
        app.music.play(loop = True, restart = True)
        setActiveScreen('game')

def pause_redrawAll(app):
    game_redrawAll(app)
    drawRect(0, 0, app.width, app.height, fill=OVERLAY_COLOR, opacity=75)

    centerX = app.width / 2
    drawLabel('Paused', centerX, 145,
              size=44, bold=True, fill=MESSAGE_COLOR)
    drawLabel('Press P or Esc to resume', centerX, 215,
              size=20, fill=MESSAGE_COLOR)
    drawControls(centerX, 295)


def pause_onKeyPress(app, key):
    if key in ('p', 'escape'):
        app.music.play(loop = True)
        setActiveScreen('game')

def victory_redrawAll(app):
    """Show the player's notes and play time after the boss falls."""
    centerX = app.width / 2
    drawRect(0, 0, app.width, app.height, fill=BACKGROUND_COLOR)

    totalSeconds = app.playSteps // app.stepsPerSecond
    minutes = totalSeconds // 60
    seconds = totalSeconds % 60

    drawLabel('The choir falls silent.', centerX, 155,
              size=44, bold=True, fill=MESSAGE_COLOR)
    drawLabel(f'Notes: {app.notes}', centerX, 245,
              size=22, fill=MESSAGE_COLOR)
    drawLabel(f'Time: {minutes}:{seconds:02d}', centerX, 285,
              size=22, fill=MESSAGE_COLOR)
    drawLabel('Press Enter to return to title', centerX, 395,
              size=18, fill=MESSAGE_COLOR)


def victory_onKeyPress(app, key):
    if key == 'enter':
        startNewGame(app)
        setActiveScreen('title')

runAppWithScreens(initialScreen='title', width=SCREEN_WIDTH, height=SCREEN_HEIGHT)

