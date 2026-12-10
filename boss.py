import random
from cmu_graphics import drawImage, drawOval
from collision import Box, boxesOverlap
from enemies import Enemy
from constants import (
    NOTE_SHADOW_COLOR,
    BOSS_WIDTH, BOSS_HEIGHT, BOSS_HEALTH, BOSS_CONTACT_DAMAGE,
    BOSS_IDLE_FRAMES, BOSS_WINDUP_FRAMES, BOSS_ATTACK_FRAMES,
    BOSS_RECOVER_FRAMES, BOSS_ATTACKS, FLASH_FRAMES, ANIMATION_TICKS,
    TILE, GRAVITY, BOSS_LEAP_SPEED, BOSS_CHARGE_SPEED, BOSS_WAVE_SPEED,
    BOSS_NOTE_SPEED, BOSS_NOTE_SPACING, BOSS_ROAR_FRAMES, BOSS_DEFEAT_FRAMES,
    BOSS_SECOND_WAVE_DELAY, BOSS_PHASE2_WAVE_HEIGHT, BOSS_PHASE2_TIME_SCALE,
)

class Projectile(Box):
    """Move an attack sprite until it hits terrain or leaves the arena."""

    def __init__(self, x, y, width, height, vx, vy, path):
        super().__init__(x, y, width, height)
        self.vx = vx
        self.vy = vy
        self.path = path

    def update(self, room):
        self.x += self.vx
        self.y += self.vy
        if self.vx:
            front = self.x if self.vx < 0 else self.x + self.width - 1
            return not room.isSolidAt(front, self.y + self.height / 2)
        return not room.isSolidAt(self.x + self.width / 2, self.y + self.height - 1)

    def draw(self, camera):
        drawImage(self.path, self.x - camera.x, self.y - camera.y,
                  width=self.width, height=self.height)


class Boss(Enemy):
    kind = 'choirmaster'   # added by Claude for Act II
    def __init__(self, x, y):
        super().__init__(x, y, BOSS_WIDTH, BOSS_HEIGHT, BOSS_HEALTH,
                         None, BOSS_CONTACT_DAMAGE)
        self.maxHealth = BOSS_HEALTH
        self.phase = 1
        self.roared = False
        self.secondWaveTimer = 0
        self.facing = -1
        self.attack = None 
        self.projectiles = []
        self.noteTargets = []
        self.lastAttack = None
        self.enterState('idle', BOSS_IDLE_FRAMES)
    
    def enterState(self, name, frames):
        if self.phase == 2 and name in ('windup', 'recover'):
            frames = round(frames * BOSS_PHASE2_TIME_SCALE)
        self.state = name
        self.stateTimer = frames

    def chooseAttack(self):
        """Choose a move different from the previous one."""
        choices = []
        for attack in BOSS_ATTACKS:
            if attack != self.lastAttack:
                choices.append(attack)

        self.attack = random.choice(choices)
        self.lastAttack = self.attack
    
    def aimNotes(self, room, player):
        """Keep the aimed note and fit the rest of the pattern inside the arena."""
        center = player.x + player.width / 2
        floor = self.y + self.height
        self.noteTargets = []
        count = 5 if self.phase == 2 else 3
        center = max(TILE + 7, min(center, room.pixelWidth - TILE - 7))
        first = center - (count // 2) * BOSS_NOTE_SPACING
        while first < TILE + 7:
            first += BOSS_NOTE_SPACING
        while first + (count - 1) * BOSS_NOTE_SPACING > room.pixelWidth - TILE - 7:
            first -= BOSS_NOTE_SPACING
        for i in range(count):
            self.noteTargets.append((first + i * BOSS_NOTE_SPACING, floor))

    def startAttack(self, player):
        """Launch the attack chosen during windup."""
        self.enterState('attack', BOSS_ATTACK_FRAMES)
        if self.attack == 'slam':
            playerCenter = player.x + player.width / 2
            bossCenter = self.x + self.width / 2

            # Aim at the player's position at takeoff.
            airSteps = 2 * BOSS_LEAP_SPEED / GRAVITY
            self.vx = (playerCenter - bossCenter) / airSteps
            self.vy = -BOSS_LEAP_SPEED
        elif self.attack == 'charge':
            self.vx = self.facing * BOSS_CHARGE_SPEED
        elif self.attack == 'sing':
            for x, floor in self.noteTargets:
                self.projectiles.append(Projectile(
                    x - 7, floor - 6 * TILE, 14, 18, 0, BOSS_NOTE_SPEED,
                    'images/boss/note.png'))
            self.noteTargets = []

    def sendWaves(self):
        floor = self.y + self.height
        height = BOSS_PHASE2_WAVE_HEIGHT if self.phase == 2 else 12
        for direction, side in [(-1, 'l'), (1, 'r')]:
            x = self.x - 24 if direction == -1 else self.x + self.width
            self.projectiles.append(Projectile(
                x, floor - height, 24, height, direction * BOSS_WAVE_SPEED, 0,
                f'images/boss/shockwave_{side}.png'))

    def update(self, room, player):
        """Advance attack timers and projectiles, then resolve movement."""
        self.flashTimer = max(0, self.flashTimer - 1)
        self.projectiles = [shot for shot in self.projectiles if shot.update(room)]
        self.stateTimer -= 1

        if self.state in ('roar', 'defeat'):
            self.applyPhysics(room)
            if self.state == 'roar' and self.stateTimer == 0:
                self.enterState('idle', BOSS_IDLE_FRAMES)
            return

        if self.secondWaveTimer > 0:
            self.secondWaveTimer -= 1
            if self.secondWaveTimer == 0:
                self.sendWaves()

        if self.state == 'idle':
            playerCenter = player.x + player.width / 2
            bossCenter = self.x + self.width / 2
            self.facing = -1 if playerCenter < bossCenter else 1
            if self.stateTimer == 0:
                self.chooseAttack()
                if self.attack == 'sing':
                    self.aimNotes(room, player)
                self.enterState('windup', BOSS_WINDUP_FRAMES)
        elif self.state == 'windup' and self.stateTimer == 0:
            self.startAttack(player)
        elif self.state == 'recover' and self.stateTimer == 0:
            self.enterState('idle', BOSS_IDLE_FRAMES)

        hitWall, onFloor = self.applyPhysics(room)
        if self.state == 'attack':
            finished = self.stateTimer == 0
            if self.attack == 'slam':
                finished = onFloor
                if onFloor:
                    self.sendWaves()
                    if self.phase == 2:
                        self.secondWaveTimer = BOSS_SECOND_WAVE_DELAY
            elif self.attack == 'charge':
                edge = max(TILE, min(self.x, room.pixelWidth - TILE - self.width))
                finished = finished or hitWall or edge != self.x
                self.x = edge
            if finished:
                self.vx = 0
                self.enterState('recover', BOSS_RECOVER_FRAMES)

    def touchingProjectile(self, player):
        for shot in self.projectiles:
            if boxesOverlap(shot, player):
                return shot
        return None

    def takeHit(self, damage, fromX):
        """Lose health and flash while holding position."""
        if self.state in ('roar', 'defeat'):
            return False
        self.health = max(0, self.health - damage)
        self.flashTimer = FLASH_FRAMES
        if self.health == 0:
            self.interruptAttack()
            self.contactDamage = 0
            self.enterState('defeat', BOSS_DEFEAT_FRAMES)
        elif self.phase == 1 and self.health <= self.maxHealth / 2:
            self.startPhaseTwo()
        return True

    def interruptAttack(self):
        self.vx = self.vy = 0
        self.flashTimer = self.secondWaveTimer = 0
        self.projectiles = []
        self.noteTargets = []

    def startPhaseTwo(self):
        self.interruptAttack()
        self.phase = 2
        self.roared = True
        self.enterState('roar', BOSS_ROAR_FRAMES)

    def isAlive(self):
        return self.state != 'defeat' or self.stateTimer > 0
    
    def poseName(self, stepCount):
        """Return the sprite pose for the current state and attack."""
        if self.state == 'roar':
            return 'singWindup'
        if self.state == 'defeat':
            return 'defeat'
        if self.state == 'idle':
            frame = (stepCount // ANIMATION_TICKS['idle']) % 2
            return f'idle_{frame}'
        if self.state == 'windup':
            return self.attack + 'Windup'
        if self.state == 'attack':
            return self.attack
        return 'recover'

    def draw(self, camera, stepCount):
        for x, floor in self.noteTargets:
            drawOval(x - camera.x, floor - camera.y - 2, 28, 5,
                     fill=NOTE_SHADOW_COLOR, opacity=70)
        for shot in self.projectiles:
            shot.draw(camera)
        pose = self.poseName(stepCount)
        direction = 'r' if self.facing == 1 else 'l'

        variant = ''
        if self.flashTimer > 0:
            variant = '_flash'
        elif self.phase == 2:
            variant = '_p2'

        path = f'images/boss/{pose}{variant}_{direction}.png'
        x = self.x + self.width / 2 - camera.x
        bottom = self.y + self.height - camera.y
        drawImage(path, x, bottom, align='bottom')
