# Act II boss. Added after submission by Claude (Anthropic), Dec 10, 2026.
import random
from math import hypot, sin
from cmu_graphics import drawImage, drawRect, drawCircle, drawLine
from collision import Box, boxesOverlap
from enemies import Enemy
from boss import Boss
from constants import (
    TILE, BOSS_CONTACT_DAMAGE, BOSS_ROAR_FRAMES, BOSS_DEFEAT_FRAMES,
    ORGANIST_WIDTH, ORGANIST_HEIGHT, ORGANIST_HEALTH, ORGANIST_PERCH_COLS,
    ORGANIST_HOVER_TILES, ORGANIST_IDLE_FRAMES, ORGANIST_WINDUP_FRAMES,
    ORGANIST_RECOVER_FRAMES, ORGANIST_FADE_FRAMES, ORGANIST_ATTACKS_PER_PERCH,
    ORGANIST_PHASE2_TIME_SCALE,
    PIPE_WIDTH, PIPE_HEIGHT, PIPE_WARN_FRAMES, PIPE_RISE_FRAMES,
    PIPE_HOLD_FRAMES, PIPE_COUNT, PIPE_COLOR, PIPE_WARN_COLOR,
    ORB_SIZE, ORB_SPEED, ORB_TURN, ORB_LIFE, ORB_COUNT,
    BEAM_THICKNESS, BEAM_WARN_FRAMES, BEAM_ACTIVE_FRAMES, BEAM_HEIGHTS,
    BEAM_COLOR, BEAM_WARN_COLOR, GOLD_COLOR, SPARK_COLOR, ROCK_DEBRIS_COLOR,
)


class Hazard(Box):
    """Something the Organist summons that hurts the player while active."""
    persistent = True       # survives hitting the player
    slashable = False

    def isActive(self):
        return True


class Pipe(Hazard):
    """An organ pipe that bursts up from the floor where a mark glows."""

    def __init__(self, centerX, floorY):
        super().__init__(centerX - PIPE_WIDTH / 2, floorY, PIPE_WIDTH, 0)
        self.floorY = floorY
        self.timer = 0

    def update(self, room, player):
        self.timer += 1
        rise = self.timer - PIPE_WARN_FRAMES
        if rise <= 0:
            grown = 0
        elif rise <= PIPE_RISE_FRAMES:
            grown = rise / PIPE_RISE_FRAMES
        elif rise <= PIPE_RISE_FRAMES + PIPE_HOLD_FRAMES:
            grown = 1
        else:
            grown = 1 - (rise - PIPE_RISE_FRAMES - PIPE_HOLD_FRAMES) / PIPE_RISE_FRAMES
        self.height = max(0, grown) * PIPE_HEIGHT
        self.y = self.floorY - self.height
        return rise <= 2 * PIPE_RISE_FRAMES + PIPE_HOLD_FRAMES

    def isActive(self):
        return self.height > TILE / 2

    def draw(self, camera):
        x = self.x - camera.x
        floor = self.floorY - camera.y
        if self.height <= 0:
            # Telegraph: a faint column where the pipe will stand, and a
            # blinking mark on the floor.
            drawRect(x, floor - PIPE_HEIGHT, PIPE_WIDTH, PIPE_HEIGHT,
                     fill=PIPE_WARN_COLOR, opacity=10 + self.timer // 3)
            if (self.timer // 4) % 2 == 0:
                drawRect(x - 2, floor - 8, PIPE_WIDTH + 4, 8, fill=PIPE_WARN_COLOR, opacity=90)
            return
        top = floor - self.height
        drawRect(x, top, PIPE_WIDTH, self.height, fill=PIPE_COLOR)
        drawRect(x + 3, top, 5, self.height, fill='white', opacity=35)
        drawRect(x + PIPE_WIDTH - 7, top, 5, self.height, fill='black', opacity=25)
        drawRect(x - 3, top, PIPE_WIDTH + 6, 8, fill=GOLD_COLOR)
        drawRect(x + 6, top + 14, PIPE_WIDTH - 12, 4, fill='black', opacity=55)


class Beam(Hazard):
    """A chord stretched across the room at one height: jump it or stay low."""

    def __init__(self, room, floorY, tilesUp):
        centerY = floorY - tilesUp * TILE
        super().__init__(TILE, centerY - BEAM_THICKNESS / 2,
                         room.pixelWidth - 2 * TILE, BEAM_THICKNESS)
        self.timer = 0

    def update(self, room, player):
        self.timer += 1
        return self.timer <= BEAM_WARN_FRAMES + BEAM_ACTIVE_FRAMES

    def isActive(self):
        return self.timer > BEAM_WARN_FRAMES

    def draw(self, camera):
        x = self.x - camera.x
        y = self.y - camera.y
        centerY = y + self.height / 2
        if not self.isActive():
            if (self.timer // 5) % 2 == 0:
                drawLine(x, centerY, x + self.width, centerY,
                         fill=BEAM_WARN_COLOR, lineWidth=2, opacity=80)
            return
        drawRect(x, y - 4, self.width, self.height + 8, fill=BEAM_COLOR, opacity=30)
        drawRect(x, y, self.width, self.height, fill=BEAM_COLOR, opacity=85)
        drawRect(x, centerY - 3, self.width, 6, fill='white')


class Orb(Hazard):
    """A slow homing note. Breaks on hitting the player, a wall, or a slash."""
    persistent = False
    slashable = True

    def __init__(self, centerX, centerY, vx, vy):
        super().__init__(centerX - ORB_SIZE / 2, centerY - ORB_SIZE / 2,
                         ORB_SIZE, ORB_SIZE)
        self.vx = vx
        self.vy = vy
        self.life = ORB_LIFE

    def update(self, room, player):
        dx = (player.x + player.width / 2) - (self.x + ORB_SIZE / 2)
        dy = (player.y + player.height / 2) - (self.y + ORB_SIZE / 2)
        distance = max(1, hypot(dx, dy))
        self.vx += (dx / distance * ORB_SPEED - self.vx) * ORB_TURN
        self.vy += (dy / distance * ORB_SPEED - self.vy) * ORB_TURN
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        centerX = self.x + ORB_SIZE / 2
        centerY = self.y + ORB_SIZE / 2
        return self.life > 0 and not room.isSolidAt(centerX, centerY)

    def draw(self, camera):
        x = self.x + ORB_SIZE / 2 - camera.x
        y = self.y + ORB_SIZE / 2 - camera.y
        fade = min(1, self.life / 30)
        drawCircle(x, y, ORB_SIZE, fill=GOLD_COLOR, opacity=int(25 * fade))
        drawCircle(x, y, ORB_SIZE / 2, fill=GOLD_COLOR, opacity=int(90 * fade))
        drawCircle(x - 2, y - 2, 3, fill='white', opacity=int(90 * fade))


class Organist(Boss):
    """A robed figure that floats above the floor and plays the room itself.

    Attacks: 'pipes' (marked floor spots erupt), 'requiem' (homing notes)
    and, in phase 2, 'cadence' (a beam at jump height or head height).
    It swaps perches every couple of attacks.
    """
    kind = 'organist'
    noteValue = 0

    def __init__(self, x, y):
        Enemy.__init__(self, x, y, ORGANIST_WIDTH, ORGANIST_HEIGHT,
                       ORGANIST_HEALTH, None, BOSS_CONTACT_DAMAGE)
        self.maxHealth = ORGANIST_HEALTH
        self.phase = 1
        self.roared = False
        self.secondWaveTimer = 0
        self.facing = -1
        self.attack = None
        self.lastAttack = None
        self.projectiles = []
        self.noteTargets = []
        self.usesGravity = False
        self.perch = 1
        self.attacksHere = 0
        self.placed = False
        self.age = 0
        self.enterState('idle', ORGANIST_IDLE_FRAMES)

    # ------------------------------------------------------------ setup
    def placeAtPerch(self, room):
        self.floorY = (room.rows - 1) * TILE
        col = ORGANIST_PERCH_COLS[self.perch]
        self.x = col * TILE + (TILE - self.width) / 2
        self.y = self.floorY - ORGANIST_HOVER_TILES * TILE - self.height
        self.placed = True

    def enterState(self, name, frames):
        if self.phase == 2 and name in ('idle', 'windup', 'recover'):
            frames = round(frames * ORGANIST_PHASE2_TIME_SCALE)
        self.state = name
        self.stateTimer = frames

    # ------------------------------------------------------------ attacks
    def chooseAttack(self):
        options = ['pipes', 'requiem']
        if self.phase == 2:
            options.append('cadence')
        choices = [attack for attack in options if attack != self.lastAttack]
        self.attack = random.choice(choices)
        self.lastAttack = self.attack

    def prepareAttack(self, room, player):
        """Put up the warning for this attack during the windup."""
        if self.attack == 'pipes':
            count = PIPE_COUNT[self.phase - 1]
            playerCol = int((player.x + player.width / 2) // TILE)
            cols = [min(max(playerCol, 2), room.cols - 3)]
            tries = 0
            while len(cols) < count and tries < 200:
                tries += 1
                col = random.randint(2, room.cols - 3)
                if all(abs(col - other) >= 3 for other in cols):
                    cols.append(col)
            for col in cols:
                self.projectiles.append(Pipe((col + 0.5) * TILE, self.floorY))
        elif self.attack == 'cadence':
            tilesUp = random.choice(BEAM_HEIGHTS)
            self.projectiles.append(Beam(room, self.floorY, tilesUp))

    def startAttack(self, player):
        if self.attack == 'requiem':
            count = ORB_COUNT[self.phase - 1]
            centerX = self.x + self.width / 2
            centerY = self.y + self.height / 3
            for i in range(count):
                spread = (i - (count - 1) / 2) * 1.2
                self.projectiles.append(Orb(centerX, centerY,
                                            spread, -2.5 + abs(spread) / 2))

    # ------------------------------------------------------------ update
    def update(self, room, player):
        if not self.placed:
            self.placeAtPerch(room)
        self.age += 1
        self.flashTimer = max(0, self.flashTimer - 1)
        self.projectiles = [hazard for hazard in self.projectiles
                            if hazard.update(room, player)]
        self.stateTimer -= 1

        if self.state not in ('vanish', 'appear', 'defeat'):
            playerCenter = player.x + player.width / 2
            self.facing = -1 if playerCenter < self.x + self.width / 2 else 1

        if self.stateTimer > 0:
            return
        if self.state == 'roar':
            self.enterState('idle', ORGANIST_IDLE_FRAMES)
        elif self.state == 'idle':
            if self.attacksHere >= ORGANIST_ATTACKS_PER_PERCH:
                self.enterState('vanish', ORGANIST_FADE_FRAMES)
            else:
                self.chooseAttack()
                self.enterState('windup', ORGANIST_WINDUP_FRAMES)
                self.prepareAttack(room, player)
        elif self.state == 'vanish':
            self.perch = 1 - self.perch
            self.attacksHere = 0
            self.placeAtPerch(room)
            self.enterState('appear', ORGANIST_FADE_FRAMES)
        elif self.state == 'appear':
            self.enterState('idle', ORGANIST_IDLE_FRAMES)
        elif self.state == 'windup':
            self.startAttack(player)
            self.attacksHere += 1
            self.enterState('attack', 30)
        elif self.state == 'attack':
            self.enterState('recover', ORGANIST_RECOVER_FRAMES)
        elif self.state == 'recover':
            self.enterState('idle', ORGANIST_IDLE_FRAMES)

    def takeHit(self, damage, fromX):
        if self.state in ('roar', 'defeat', 'vanish'):
            return False
        return super().takeHit(damage, fromX)

    def touchingProjectile(self, player):
        for hazard in self.projectiles:
            if hazard.isActive() and boxesOverlap(hazard, player):
                return hazard
        return None

    # ------------------------------------------------------------ drawing
    def poseName(self, stepCount):
        if self.state == 'defeat':
            return 'defeat'
        if self.state in ('windup', 'roar'):
            return 'cast'
        if self.state == 'attack':
            return 'attack'
        if self.state == 'recover':
            return 'tired'
        frame = (stepCount // 20) % 2
        return f'idle_{frame}'

    def draw(self, camera, stepCount):
        for hazard in self.projectiles:
            hazard.draw(camera)

        opacity = 100
        if self.state == 'vanish':
            opacity = int(100 * self.stateTimer / ORGANIST_FADE_FRAMES)
        elif self.state == 'appear':
            opacity = int(100 * (1 - self.stateTimer / ORGANIST_FADE_FRAMES))
        if opacity <= 0:
            return

        variant = ''
        if self.flashTimer > 0:
            variant = '_flash'
        elif self.phase == 2:
            variant = '_p2'
        direction = 'r' if self.facing == 1 else 'l'
        pose = self.poseName(stepCount)
        bob = 0 if self.state == 'defeat' else 4 * sin(self.age * 0.05)
        x = self.x + self.width / 2 - camera.x
        bottom = self.y + self.height - camera.y + bob
        drawImage(f'images/organist/{pose}{variant}_{direction}.png', x, bottom,
                  align='bottom', opacity=max(0, min(100, opacity)))
