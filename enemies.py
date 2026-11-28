from cmu_graphics import drawRect, drawLabel, drawCircle
from collision import moveAndCollideX, moveAndCollideY
from constants import (
    DUMMY_WIDTH, DUMMY_HEIGHT, DUMMY_COLOR, DUMMY_HEALTH,
    FLASH_FRAMES, FLASH_COLOR, ENEMY_KNOCKBACK_SPEED,
    KNOCKBACK_FRICTION, STOP_THRESHOLD, GRAVITY, MAX_FALL_SPEED,
    SPIKE, CONTACT_DAMAGE, TILE, ENEMY_KNOCKBACK_FRAMES,
    CRAWLER_WIDTH, CRAWLER_HEIGHT, CRAWLER_SPEED,
    CRAWLER_HEALTH, CRAWLER_COLOR,
    WISP_SIZE, WISP_HEALTH, WISP_COLOR,
    WISP_ACCELERATION, WISP_MAX_SPEED, WISP_SIGHT_RANGE,
    CHARGER_WIDTH, CHARGER_HEIGHT, CHARGER_HEALTH, CHARGER_COLOR,
    CHARGER_PATROL_SPEED, CHARGER_CHARGE_SPEED,
    CHARGER_SIGHT_RANGE, CHARGER_SIGHT_HEIGHT,
    WINDUP_FRAMES, CHARGE_FRAMES, RECOVER_FRAMES,

)
from math import hypot

class Enemy:
    def __init__(self, x, y, width, height, health, color, contactDamage = 0):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.health = health
        self.color = color
        self.contactDamage = contactDamage

        self.vx = 0
        self.vy = 0
        self.flashTimer = 0
        self.knockbackTimer = 0
        self.usesGravity = True

    def takeHit(self, damage, fromX):
        """Lose health and move away from the attacker's center."""
        self.health = max(0, self.health - damage)
        self.flashTimer = FLASH_FRAMES
        self.knockbackTimer = ENEMY_KNOCKBACK_FRAMES

        centerX = self.x + self.width / 2
        if fromX < centerX:
            self.vx = ENEMY_KNOCKBACK_SPEED
        else:
            self.vx = -ENEMY_KNOCKBACK_SPEED

    def update(self, room, player):
        """Let a stationary enemy slide to a stop after a hit."""
        self.flashTimer = max(0, self.flashTimer - 1)
        self.knockbackTimer = max(0, self.knockbackTimer - 1)
        self.applyFriction()
        self.applyPhysics(room)
    
    def applyFriction(self):
        self.vx *= KNOCKBACK_FRICTION
        if abs(self.vx) < STOP_THRESHOLD:
            self.vx = 0

    def applyPhysics(self, room):
        """Move on both axes and apply gravity to grounded enemy types."""
        hitWall = moveAndCollideX(self, room, self.vx)

        if self.usesGravity:
            self.vy = min(self.vy + GRAVITY, MAX_FALL_SPEED)

        hitY = moveAndCollideY(self, room, self.vy)
        return hitWall, hitY == 'floor'

    def groundAhead(self, room, direction):
        """Check for support just beyond the foot facing this direction."""
        if direction == 1:
            probeX = self.x + self.width + 1
        else:
            probeX = self.x - 1

        feet = self.y + self.height
        stepX = probeX + direction * abs(self.vx)
        if room.tileAt(int(stepX // TILE), int((feet - 1) // TILE)) == SPIKE:
            return False

        probeY = feet + 1
        return room.isSolidAt(probeX, probeY)

    def draw(self, camera):
        screenX = self.x - camera.x
        screenY = self.y - camera.y

        color = self.color
        if self.flashTimer > 0:
            color = FLASH_COLOR

        drawRect(screenX, screenY, self.width, self.height, fill=color)
        drawLabel(str(self.health), screenX + self.width / 2, screenY - 10,
                  fill='white')

    def isAlive(self):
        return self.health > 0


class Dummy(Enemy):
    def __init__(self, x, y):
        super().__init__(x, y, DUMMY_WIDTH, DUMMY_HEIGHT,
                         DUMMY_HEALTH, DUMMY_COLOR, CONTACT_DAMAGE)

class Crawler(Enemy):
    """Patrol a floor or platform and turn before walking off its edge."""

    def __init__(self, x, y):
        super().__init__(x, y, CRAWLER_WIDTH, CRAWLER_HEIGHT,
                         CRAWLER_HEALTH, CRAWLER_COLOR, CONTACT_DAMAGE)
        self.direction = 1

    

    def update(self, room, player):
        """Slide during knockback, then resume partolling."""
        if self.knockbackTimer > 0:
            if self.vx != 0:
                slideDirection = 1 if self.vx > 0 else -1
                if not self.groundAhead(room, slideDirection):
                    self.vx = 0

            super().update(room, player)
            return
        
        self.flashTimer = max(0, self.flashTimer - 1)
        self.vx = self.direction * CRAWLER_SPEED
        hitWall, onFloor = self.applyPhysics(room)

        if hitWall or (onFloor and not self.groundAhead(room, self.direction)):
            self.direction *= -1
    
    def draw(self, camera):
        """Draw an eye on the side the crawler is facing."""
        """Place the 3-pixel-wide eye 3 pixels inside the edge the crawler is facing."""
        super().draw(camera)
        
        if self.direction == 1:
            eyeX = self.x + self.width - 6
        else:
            eyeX = self.x + 3

        drawRect(eyeX - camera.x, self.y + 4 - camera.y,
                 3, 3, fill='black')

class Wisp(Enemy):
    """Hover in place and accelerate toward a nearby player."""

    def __init__(self, x, y):
        super().__init__(x, y, WISP_SIZE, WISP_SIZE,
                        WISP_HEALTH, WISP_COLOR, CONTACT_DAMAGE)
        self.usesGravity = False
    
    def update(self, room, player):
        self.flashTimer = max(0, self.flashTimer - 1)

        dx = (player.x + player.width / 2) - (self.x + self.width / 2)
        dy = (player.y + player.height / 2) - (self.y + self.height / 2)
        # triangle hypotenuse calculation, shortest distance in other words
        distance = hypot(dx, dy)

        if self.knockbackTimer > 0 or distance > WISP_SIGHT_RANGE:
            self.applyFriction()
            self.vy *= KNOCKBACK_FRICTION
            if abs(self.vy) < STOP_THRESHOLD:
                self.vy = 0
        else:
            divisor = max(1, distance)
            self.vx += dx / divisor * WISP_ACCELERATION
            self.vy += dy / divisor * WISP_ACCELERATION
        
        speed = hypot(self.vx, self.vy)
        if self.knockbackTimer == 0 and speed > WISP_MAX_SPEED:
            scale = WISP_MAX_SPEED / speed
            self.vx *= scale
            self.vy *= scale
        self.applyPhysics(room)
        self.knockbackTimer = max(0, self.knockbackTimer - 1)

    def draw(self, camera):
        """Draw the wisp at the center of its collision box."""
        centerX = self.x + self.width / 2 - camera.x
        centerY = self.y + self.height / 2 - camera.y
        color = FLASH_COLOR if self.flashTimer > 0 else self.color
        
        drawCircle(centerX, centerY, self.width / 2, fill=color)
        drawLabel(str(self.health), centerX, centerY - self.height / 2 - 10,
                 fill='white')

class Charger(Enemy):
    """Patrol, warn the player, charge, then pause to recover."""

    def __init__(self, x, y):
        super().__init__(x, y, CHARGER_WIDTH, CHARGER_HEIGHT,
                        CHARGER_HEALTH, CHARGER_COLOR, CONTACT_DAMAGE)
        self.direction = 1
        self.enterState('patrol', 0)
    
    def enterState(self, name, frames):
        """Start a state with its full timer."""
        self.state = name
        self.stateTimer = frames
        self.vx = 0
        self.contactDamage = 0 if name == 'recover' else CONTACT_DAMAGE

    def seesPlayer(self, player):
        dx = (player.x + player.width / 2) - (self.x + self.width / 2)
        dy = (player.y + player.height / 2) - (self.y + self.height / 2)
        return abs(dx) < CHARGER_SIGHT_RANGE and abs(dy) < CHARGER_SIGHT_HEIGHT
    
    def update(self, room, player):
        """Run knockback or one state action per step."""
        self.stateTimer = max(0, self.stateTimer - 1)

        if self.knockbackTimer > 0:
            if self.vx != 0:
                slideDirection = 1 if self.vx > 0 else -1
                if not self.groundAhead(room, slideDirection):
                    self.vx = 0
            super().update(room, player)
            return
        self.flashTimer = max(0, self.flashTimer - 1)

        if self.state == 'patrol':
            self.updatePatrol(room, player)
        elif self.state == 'windup':
            self.updateWindup(room)
        elif self.state == 'charge':
            self.updateCharge(room)
        elif self.state == 'recover':
            self.updateRecover(room)
    
    def updatePatrol(self, room, player):
        if self.seesPlayer(player):
            playerCenter = player.x + player.width / 2
            myCenter = self.x + self.width / 2
            self.direction = 1 if playerCenter >= myCenter else -1
            self.enterState('windup', WINDUP_FRAMES)
            self.applyPhysics(room)
            return
        
        self.vx = self.direction * CHARGER_PATROL_SPEED
        hitWall, onFloor = self.applyPhysics(room)
        if hitWall or (onFloor and not self.groundAhead(room, self.direction)):
            self.direction *= -1

    def updateWindup(self, room):
        self.vx = 0
        self.applyPhysics(room)
        if self.stateTimer == 0:
            self.enterState('charge', CHARGE_FRAMES)

    def updateCharge(self, room):
        if not self.groundAhead(room, self.direction):
            self.enterState('recover', RECOVER_FRAMES)
            self.applyPhysics(room)
            return
        
        self.vx = self.direction * CHARGER_CHARGE_SPEED
        hitWall, onFloor = self.applyPhysics(room)
        reachedEdge = onFloor and not self.groundAhead(room, self.direction)
        if hitWall or reachedEdge or self.stateTimer == 0:
            self.enterState('recover', RECOVER_FRAMES)

    def updateRecover(self, room):
        self.vx = 0
        self.applyPhysics(room)
        if self.stateTimer == 0:
            self.enterState('patrol', 0)
    
    def takeHit(self, damage, fromX):
        """Keep charging through a hit, but still lose health and flash."""
        if self.state == 'charge':
            self.health = max(0, self.health - damage)
            self.flashTimer = FLASH_FRAMES
        else:
            super().takeHit(damage, fromX)

    def draw(self, camera):
        """Show the charge direction, windup flash, and recovery state."""
        x = self.x - camera.x
        y = self.y - camera.y
        color = self.color

        if self.flashTimer > 0:
            color = FLASH_COLOR
        elif self.state == 'windup' and (self.stateTimer // 4) % 2 == 0:
            color = 'white'
        elif self.state == 'recover':
            color = 'dimGray'

        drawRect(x, y, self.width, self.height, fill=color)

        eyeX = x + self.width - 7 if self.direction == 1 else x + 3
        drawRect(eyeX, y + 5, 4, 3, fill='black')
        drawLabel(str(self.health), x + self.width / 2, y - 10, fill='white')


ENEMY_TYPES = {
    'd' : Dummy,
    'c' : Crawler,
    'w' : Wisp,
    'h' : Charger,
}

def makeEnemy(char, col, row):
    """Create an enemy at its spawn tile."""
    enemyClass = ENEMY_TYPES[char]
    """Basically the same as enemyClass = Crawler."""
    """Since we're searching for which type of enemy being spawned."""
    enemy = enemyClass(0, 0)

    enemy.x = col * TILE + (TILE - enemy.width) / 2
    enemy.y = (row + 1) * TILE - enemy.height
    return enemy


