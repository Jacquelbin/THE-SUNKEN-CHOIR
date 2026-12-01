import random
from cmu_graphics import drawImage, drawOval
from collision import Box, boxesOverlap
from enemies import Enemy
from constants import (
    BOSS_WIDTH, BOSS_HEIGHT, BOSS_HEALTH, BOSS_CONTACT_DAMAGE,
    BOSS_IDLE_FRAMES, BOSS_WINDUP_FRAMES, BOSS_ATTACK_FRAMES,
    BOSS_RECOVER_FRAMES, BOSS_ATTACKS, FLASH_FRAMES, ANIMATION_TICKS,
    TILE, GRAVITY, BOSS_LEAP_SPEED, BOSS_CHARGE_SPEED, BOSS_WAVE_SPEED,
    BOSS_NOTE_SPEED, BOSS_NOTE_SPACING,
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
        drawImage(self.path, self.x - camera.x, self.y - camera.y)


class Boss(Enemy):
    def __init__(self, x, y):
        super().__init__(x, y, BOSS_WIDTH, BOSS_HEIGHT, BOSS_HEALTH,
                         None, BOSS_CONTACT_DAMAGE)
        self.maxHealth = BOSS_HEALTH
        self.phase = 1
        self.facing = -1
        self.attack = None 
        self.projectiles = []
        self.noteTargets = []
        self.lastAttack = None
        self.enterState('idle', BOSS_IDLE_FRAMES)
    
    def enterState(self, name, frames):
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
        """Mark three landing spots when the windup starts."""
        center = player.x + player.width / 2
        floor = self.y + self.height
        self.noteTargets = []
        for offset in (-BOSS_NOTE_SPACING, 0, BOSS_NOTE_SPACING):
            x = center + offset
            if TILE + 7 <= x <= room.pixelWidth - TILE - 7:
                self.noteTargets.append((x, floor))

    def startAttack(self, player):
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
        for direction, side in [(-1, 'l'), (1, 'r')]:
            x = self.x - 24 if direction == -1 else self.x + self.width
            self.projectiles.append(Projectile(
                x, floor - 12, 24, 12, direction * BOSS_WAVE_SPEED, 0,
                f'images/boss/shockwave_{side}.png'))

    def update(self, room, player):
        self.flashTimer = max(0, self.flashTimer - 1)
        self.projectiles = [shot for shot in self.projectiles if shot.update(room)]
        self.stateTimer -= 1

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
        self.health = max(0, self.health - damage)
        self.flashTimer = FLASH_FRAMES
    
    def poseName(self, stepCount):
        """Return the sprite pose for the current state and attack."""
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
                     fill='salmon', opacity=70)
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
