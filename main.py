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
    OVERLAY_COLOR, HITBOX_COLOR, MUSIC_FILE,
    SFX_NAMES, SFX_FOLDER, DUST_COLOR, SPARK_COLOR, HURT_COLOR, GOLD_COLOR,
    DASH_TRAIL_COLOR, ROCK_DEBRIS_COLOR, FLASH_COLOR, FADE_FRAMES,
    RESPAWN_FADE_FRAMES, BOSS_FLASH_FRAMES, FLASH_OVERLAY_COLOR,
    DART_DAMAGE, ARENA_DOORS, ORGANIST_MARKER,
)
from enemies import makeEnemy, ENEMY_TYPES
from collision import Box, boxesOverlap
from ui import drawHud, drawBossBar, drawDialogue, drawShop, drawControls, drawBackground
from boss import Boss
from currency import Note
from dialogue import Dialogue
from shop import Shop
from effects import burst, puff, updateParticles, drawParticles
from organist import Organist
from worldmap import drawWorldMap



def onAppStart(app):
    ENEMY_TYPES['b'] = Boss
    ENEMY_TYPES[ORGANIST_MARKER] = Organist
    app.title = 'THE SUNKEN CHOIR'
    app.noteSound = Sound('note_tick.wav')
    app.music = Sound(MUSIC_FILE)
    # Sound effects and particles added after submission by Claude.
    app.sounds = {}
    for name in SFX_NAMES:
        app.sounds[name] = Sound(f'{SFX_FOLDER}/{name}.wav')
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
    app.particles = []
    app.fadeTimer = 0
    app.flashTimer = 0
    app.visited = set()
    respawn(app)

def loadEnemies(app):
    """Build fresh enemies from the current room's spawn markers."""
    app.enemies = []
    app.droppedNotes = []
    app.darts = []
    app.boss = None
    app.arenaLocked = False
    for char, col, row in app.room.enemySpawns:
        if char == 'b' and 'boss-defeated' in app.worldState:
            continue
        if char == ORGANIST_MARKER and 'organist-defeated' in app.worldState:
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
    app.visited.add(roomName)

    app.hitStopTimer = 0
    app.camera.snapTo(app.player, app.room)
    app.particles = []
    app.fadeTimer = RESPAWN_FADE_FRAMES


def playSound(app, name):
    """Play one sound effect from the start (added by Claude)."""
    app.sounds[name].play(restart=True)


def handlePlayerEvents(app):
    """Turn what the player did this step into sounds and particles."""
    player = app.player
    feetX = player.x + player.width / 2
    feetY = player.y + player.height
    for event in player.events:
        if event == 'jump':
            playSound(app, 'jump')
            if player.coyoteTimer == 0 and player.vy < 0:
                puff(app.particles, feetX, feetY, 4, DUST_COLOR, 1.5)
        elif event == 'airJump':
            burst(app.particles, feetX, feetY, 8, 2.5, DASH_TRAIL_COLOR,
                  life=14, size=3, gravity=0.05)
        elif event == 'land':
            playSound(app, 'land')
            puff(app.particles, feetX, feetY, 8, DUST_COLOR)
        elif event == 'wallJump':
            wallX = player.x + (player.width if player.vx < 0 else 0)
            puff(app.particles, wallX, player.y + player.height / 2, 6, DUST_COLOR, 1.5)
        elif event == 'dash':
            playSound(app, 'dash')
        elif event == 'slash':
            playSound(app, 'slash')
    player.events = []

    if player.dashTimer > 0:
        burst(app.particles, feetX, player.y + player.height / 2, 1, 0.4,
              DASH_TRAIL_COLOR, life=12, size=5, gravity=0)
    if player.wallSliding and app.stepCount % 5 == 0:
        wallX = player.x + (player.width if player.wallDir == 1 else 0)
        puff(app.particles, wallX, player.y + player.height - 4, 1, DUST_COLOR, 0.5)

def onScreen(app, x, y):
    """Whether a world point is inside the camera's view."""
    return (app.camera.x <= x <= app.camera.x + app.width and
            app.camera.y <= y <= app.camera.y + app.height)


def updateTraps(app):
    """Fire launchers, move darts, and crumble slabs (added by Claude)."""
    for launcher in app.room.launchers:
        dart = launcher.update()
        if dart is not None:
            app.darts.append(dart)
            if onScreen(app, launcher.centerX(), launcher.centerY()):
                playSound(app, 'dart')
    app.darts = [dart for dart in app.darts if dart.update(app.room)]

    for col, row in app.room.updateCrumbles(app.player):
        burst(app.particles, (col + 0.5) * TILE, (row + 0.4) * TILE, 6, 2,
              ROCK_DEBRIS_COLOR, life=34, size=5, gravity=0.3)
        if onScreen(app, (col + 0.5) * TILE, row * TILE):
            playSound(app, 'crumble')


def checkDarts(app):
    """A dart that reaches the player hurts them and breaks."""
    if app.invincible:
        return
    player = app.player
    for dart in app.darts:
        if boxesOverlap(dart, player):
            if player.takeDamage(DART_DAMAGE, dart.x + dart.width / 2):
                playSound(app, 'hurt')
                burst(app.particles, player.x + player.width / 2,
                      player.y + player.height / 2, 10, 3, HURT_COLOR,
                      life=20, size=4)
                app.camera.shake(SHAKE_FRAMES, SHAKE_STRENGTH)
                app.hitStopTimer = HURT_STOP_FRAMES
            app.darts.remove(dart)
            return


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
    for dart in app.darts:
        dart.draw(app.camera)

    app.player.draw(app.camera, app.stepCount)
    drawParticles(app.particles, app.camera)

    if app.showHitboxes:
        drawHitbox(app.player, app.camera)

        for enemy in app.enemies:
            drawHitbox(enemy, app.camera)
        
        if app.player.currentSlash is not None:
            drawHitbox(app.player.currentSlash, app.camera)

    if (app.dialogue is None and app.shop is None 
        and merchant is not None and merchant.isNear(app.player)):
        merchant.drawPrompt(app.camera)

    if app.fadeTimer > 0:
        opacity = int(100 * app.fadeTimer / FADE_FRAMES)
        drawRect(0, 0, app.width, app.height, fill=OVERLAY_COLOR,
                 opacity=min(100, opacity))
    if app.flashTimer > 0:
        drawRect(0, 0, app.width, app.height, fill=FLASH_OVERLAY_COLOR,
                 opacity=int(80 * app.flashTimer / BOSS_FLASH_FRAMES))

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
    app.visited.add(roomName)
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
    app.particles = []
    app.fadeTimer = FADE_FRAMES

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
            color = enemy.color if enemy.color is not None else FLASH_COLOR
            burst(app.particles, centerX, centerY, 18, 4, color, life=30, size=5)
            playSound(app, 'enemy_die')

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
    if app.fadeTimer > 0:
        app.fadeTimer -= 1
    if app.flashTimer > 0:
        app.flashTimer -= 1
    app.particles = updateParticles(app.particles)

    if app.hitStopTimer > 0:
        app.hitStopTimer -= 1
        return
    
    if app.room.gateSlideTimer > 0:
        app.room.gateSlideTimer -= 1

    removeDeadEnemies(app)

    slash = app.player.update(app.room)
    handlePlayerEvents(app)
    if app.boss and not app.arenaLocked and app.player.x + app.player.width / 2 >= 4 * TILE:
        lockArena(app)
        
    for enemy in app.enemies:
        if enemy is app.boss and not app.arenaLocked:
            continue
        enemy.update(app.room, app.player)
    updateTraps(app)

    updateAttack(app, slash)
    updateBossEvents(app)
    checkContact(app)
    checkDarts(app)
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
    """Seal the arena's doors when the boss fight begins."""
    for letter in ARENA_DOORS.get(app.room.name, []):
        if letter in app.room.doors:
            app.room.setDoorLocked(letter, True)
    app.arenaLocked = True
    if app.boss.kind == 'organist':
        showMessage(app, 'The Organist lays its hands on the keys')
    else:
        showMessage(app, 'The Choirmaster rises')


def unlockArena(app):
    """Reopen the arena; doors whose requirement isn't met stay sealed."""
    freshRoom = Room(ROOMS[app.room.name], app.room.name, app.worldState)
    for letter in ARENA_DOORS.get(app.room.name, []):
        if letter in app.room.doors:
            col, row = app.room.doors[letter]
            sealed = freshRoom.tiles[row][col] != letter
            app.room.setDoorLocked(letter, sealed)
    app.arenaLocked = False


def updateBossEvents(app):
    """Shake the camera on a roar and open the victory screen after defeat."""
    boss = app.boss
    if boss is None:
        return
    if boss.roared:
        app.camera.shake(2 * SHAKE_FRAMES, 2 * SHAKE_STRENGTH)
        boss.roared = False
    if not boss.isAlive():
        app.enemies.remove(boss)
        app.boss = None
        if boss.kind == 'organist':
            app.worldState.add('organist-defeated')
            unlockArena(app)
            app.music.pause()
            setActiveScreen('victory')
        else:
            # Act II: the Choirmaster's fall opens the way on, not the ending.
            app.worldState.add('boss-defeated')
            unlockArena(app)
            showMessage(app, 'Behind the altar, a door grinds open...')
            playSound(app, 'crumble')
            app.camera.shake(2 * SHAKE_FRAMES, SHAKE_STRENGTH)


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
        app.abilities.add('wallJump')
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
        if app.boss is None and 'boss-defeated' not in app.worldState:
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
    elif key == '8':
        app.worldState.add('boss-defeated')
        enterRoom(app, 'bellows', 'N')
    elif key == '9':
        app.worldState.add('boss-defeated')
        app.abilities.update({'dash', 'doubleJump', 'wallJump'})
        enterRoom(app, 'organLoft', 'Q')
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
            if app.shop.buy(app):
                playSound(app, 'buy')
        elif key == 'escape':
            app.shop = None
        return
    
    if key in ('p', 'escape'):
        app.player.inputDirection = 0
        app.music.pause()
        setActiveScreen('pause')
        return

    if key == 'm':
        app.player.inputDirection = 0
        setActiveScreen('map')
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
            playSound(app, 'hit')
            hitX = enemy.x + enemy.width / 2 - player.facing * enemy.width / 3
            burst(app.particles, hitX, enemy.y + enemy.height / 2, 7, 3.5,
                  SPARK_COLOR, life=12, size=3, gravity=0.1)
            if enemy is app.boss and enemy.health == 0:
                app.hitStopTimer = BOSS_DEFEAT_STOP
                app.camera.shake(3 * SHAKE_FRAMES, 2 * SHAKE_STRENGTH)
                app.flashTimer = BOSS_FLASH_FRAMES

    # Slashing the Organist's homing notes (Act II, added by Claude).
    boss = app.boss
    if boss is not None:
        for shot in list(boss.projectiles):
            if getattr(shot, 'slashable', False) and boxesOverlap(slash, shot):
                boss.projectiles.remove(shot)
                playSound(app, 'parry')
                burst(app.particles, shot.x + shot.width / 2, shot.y + shot.height / 2,
                      10, 3, GOLD_COLOR, life=16, size=3)

    # Cutting a dart out of the air (added by Claude).
    survivingDarts = []
    for dart in app.darts:
        if boxesOverlap(slash, dart):
            playSound(app, 'parry')
            burst(app.particles, dart.x + dart.width / 2, dart.y + dart.height / 2,
                  8, 3, SPARK_COLOR, life=14, size=3)
        else:
            survivingDarts.append(dart)
    app.darts = survivingDarts

    room = app.room
    for lever in room.levers:
        if not lever.isPulled and boxesOverlap(slash, lever):
            lever.isPulled = True
            app.worldState.add('gate-' + room.name)
            room.openGates()
            app.hitStopTimer = HIT_STOP_FRAMES
            playSound(app, 'hit')

    if 'wall' not in player.alreadyHit and room.slashHitsWall(slash):
        player.alreadyHit.add('wall')
        room.wallHits += 1
        strength = SHAKE_STRENGTH / 2
        wallX = slash.x + slash.width / 2
        burst(app.particles, wallX, slash.y + slash.height / 2, 6, 3,
              ROCK_DEBRIS_COLOR, life=20, size=4)
        playSound(app, 'hit')
        if room.wallHits == WALL_HITS:
            col, row = room.wallTiles[-1]
            for wallCol, wallRow in room.wallTiles:
                burst(app.particles, (wallCol + 0.5) * TILE, (wallRow + 0.5) * TILE,
                      8, 4, ROCK_DEBRIS_COLOR, life=36, size=6)
            room.breakWall()
            app.worldState.add('wall-' + room.name)
            strength = SHAKE_STRENGTH
            playSound(app, 'crumble')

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
            playSound(app, 'pickup')
            burst(app.particles, pickup.x + TILE / 2, pickup.y + TILE / 2, 24, 4,
                  GOLD_COLOR, life=40, size=4, gravity=0.05)
            app.hitStopTimer = PICKUP_FREEZE_FRAMES
            return

def checkLanterns(app):
    """Activate and heal once when touching a different lantern."""
    for lantern in app.room.lanterns:
        location = (app.room.name, lantern.col, lantern.row)
        if location != app.checkpoint and boxesOverlap(app.player, lantern):
            app.checkpoint = location
            app.player.masks = app.player.maxMasks()
            playSound(app, 'lantern')
            burst(app.particles, lantern.x + TILE / 2, lantern.y + TILE / 3, 16, 2.5,
                  GOLD_COLOR, life=45, size=3, gravity=-0.03, upward=True)
            return


def checkSpikes(app):
    if app.invincible or not app.room.overlapsSpike(app.player):
        return False

    hurtX = app.player.x + app.player.width / 2
    hurtY = app.player.y + app.player.height / 2
    burst(app.particles, hurtX, hurtY, 10, 3, HURT_COLOR, life=20, size=4)
    playSound(app, 'hurt')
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
            playSound(app, 'hurt')
            burst(app.particles, player.x + player.width / 2,
                  player.y + player.height / 2, 10, 3, HURT_COLOR, life=20, size=4)
            if shot is not None and not getattr(shot, 'persistent', False):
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

    drawLabel('The last note fades.', centerX, 155,
              size=44, bold=True, fill=MESSAGE_COLOR)
    drawLabel(f'Notes: {app.notes}', centerX, 245,
              size=22, fill=MESSAGE_COLOR)
    drawLabel(f'Time: {minutes}:{seconds:02d}', centerX, 285,
              size=22, fill=MESSAGE_COLOR)
    drawLabel('Press Enter to return to title', centerX, 395,
              size=18, fill=MESSAGE_COLOR)


def map_redrawAll(app):
    """The world map over the frozen game (Act II, added by Claude)."""
    game_redrawAll(app)
    drawWorldMap(app)


def map_onKeyPress(app, key):
    if key in ('m', 'escape'):
        setActiveScreen('game')


def victory_onKeyPress(app, key):
    if key == 'enter':
        startNewGame(app)
        setActiveScreen('title')

runAppWithScreens(initialScreen='title', width=SCREEN_WIDTH, height=SCREEN_HEIGHT)

