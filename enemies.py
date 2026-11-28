from cmu_graphics import drawRect, drawLabel, drawCircle
from collision import moveAndCollideX, moveAndCollideY
from constants import (
    DUMMY_WIDTH, DUMMY_HEIGHT, DUMMY_COLOR, DUMMY_HEALTH,
    FLASH_FRAMES, FLASH_COLOR, ENEMY_KNOCKBACK_SPEED,
    KNOCKBACK_FRICTION, STOP_THRESHOLD, GRAVITY, MAX_FALL_SPEED,
    CONTACT_DAMAGE, TILE, ENEMY_KNOCKBACK_FRAMES,
    CRAWLER_WIDTH, CRAWLER_HEIGHT, CRAWLER_SPEED,
    CRAWLER_HEALTH, CRAWLER_COLOR,
    WISP_SIZE, WISP_HEALTH, WISP_COLOR,
    WISP_ACCELERATION, WISP_MAX_SPEED, WISP_SIGHT_RANGE,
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

    def groundAhead(self, room, direction):
        """Check for support just beyond the foot facing this direction."""
        if direction == 1:
            probeX = self.x + self.width + 1
        else:
            probeX = self.x - 1

        probeY = self.y + self.height + 1
        return room.isSolidAt(probeX, probeY)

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

ENEMY_TYPES = {
    'd' : Dummy,
    'c' : Crawler,
    'w' : Wisp,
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

