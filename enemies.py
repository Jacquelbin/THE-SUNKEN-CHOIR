from cmu_graphics import drawRect, drawLabel, drawImage, drawLine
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
    ANIMATION_TICKS, TEXT_COLOR,
    HANGER_WIDTH, HANGER_HEIGHT, HANGER_HEALTH, HANGER_COLOR,
    HANGER_TRIGGER_X, HANGER_THREAD_COLOR,
)
from math import hypot
from sprites import SPRITES, pickFrame

class Enemy:

    noteValue = 0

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
        self.spriteName = None
        self.direction = None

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

    def useFlashFrame(self):
        return self.flashTimer > 0
    
    def draw(self, camera, stepCount):
        """Draw the enemy and keep its health label above the hitbox."""
        x = self.x - camera.x
        y = self.y - camera.y
        centerX = x + self.width / 2
        bottom = y + self.height

        if self.spriteName is None:
            color = FLASH_COLOR if self.useFlashFrame() else self.color
            drawRect(x, y, self.width, self.height, fill = color)
        else:
            animation = self.animationName()
            key = animation
            if self.useFlashFrame():
                key += '_flash'

            direction = None
            if self.direction == 1:
                direction = 'r'
            elif self.direction == -1:
                direction = 'l'

            frames = SPRITES[self.spriteName][key][direction]
            ticks = ANIMATION_TICKS.get(animation, 1)
            path = pickFrame(frames, stepCount, ticks)
            drawImage(path, centerX, bottom, align = 'bottom')

        drawLabel(str(self.health), centerX, y - 10, fill = TEXT_COLOR)

    def isAlive(self):
        return self.health > 0


class Dummy(Enemy):
    """A stationary training target that refills its health."""

    def __init__(self, x, y):
        super().__init__(x, y, DUMMY_WIDTH, DUMMY_HEIGHT,
                         DUMMY_HEALTH, DUMMY_COLOR, 0)
        self.spriteName = 'dummy'

    def animationName(self):
        return 'idle'
    
    def isAlive(self):
        return True
    
    def takeHit(self, damage, fromX):
        super().takeHit(damage, fromX)
        self.vx = 0
        if self.health == 0:
            self.health = DUMMY_HEALTH

class Crawler(Enemy):

    noteValue = 2

    # Turn at walls and platform edges while patrolling.

    def __init__(self, x, y):
        super().__init__(x, y, CRAWLER_WIDTH, CRAWLER_HEIGHT,
                         CRAWLER_HEALTH, CRAWLER_COLOR, CONTACT_DAMAGE)
        self.direction = 1
        self.spriteName = 'crawler'

    

    def update(self, room, player):
        """Slide during knockback, then resume patrolling."""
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
    
    def animationName(self):
        return 'walk'

class Wisp(Enemy):

    noteValue = 2

    # Hover until the player comes within sight range.

    def __init__(self, x, y):
        super().__init__(x, y, WISP_SIZE, WISP_SIZE,
                        WISP_HEALTH, WISP_COLOR, CONTACT_DAMAGE)
        self.usesGravity = False
        self.spriteName = 'wisp'
    
    def update(self, room, player):
        """Chase the player in range or slow to a hover after losing sight."""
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

    def animationName(self):
        return 'fly'

class Charger(Enemy):

    noteValue = 4
    
    # Patrol, wind up, charge, then recover.

    def __init__(self, x, y):
        super().__init__(x, y, CHARGER_WIDTH, CHARGER_HEIGHT,
                        CHARGER_HEALTH, CHARGER_COLOR, CONTACT_DAMAGE)
        self.direction = 1
        self.spriteName = 'charger'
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

    def animationName(self):
        if self.state == 'patrol':
            return 'walk'
        return self.state

    def useFlashFrame(self):
        if self.flashTimer > 0:
            return True
        return self.state == 'windup' and (self.stateTimer // 4) % 2 == 0
        # Integer division groups the timer into blocks of 4 steps, 
        # and % 2 alternates between the flash and normal sprites.


class Hanger(Crawler):
    """A living bell on the ceiling: drops when the player passes below,
    then walks like a Crawler. (Added after submission by Claude.)"""

    noteValue = 3

    def __init__(self, x, y):
        Enemy.__init__(self, x, y, HANGER_WIDTH, HANGER_HEIGHT,
                       HANGER_HEALTH, HANGER_COLOR, CONTACT_DAMAGE)
        self.direction = 1
        self.spriteName = 'hanger'
        self.state = 'hang'
        self.usesGravity = False
        self.anchorY = None

    def hangFromCeiling(self):
        """Move up to the top of the spawn tile, under the ceiling."""
        self.y = (self.y // TILE) * TILE
        self.anchorY = self.y

    def drop(self, player):
        self.state = 'fall'
        self.usesGravity = True
        self.vx = 0
        playerCenter = player.x + player.width / 2 if player else self.x
        self.direction = 1 if playerCenter >= self.x + self.width / 2 else -1

    def update(self, room, player):
        if self.state == 'hang':
            self.flashTimer = max(0, self.flashTimer - 1)
            dx = (player.x + player.width / 2) - (self.x + self.width / 2)
            if abs(dx) < HANGER_TRIGGER_X and player.y > self.y:
                self.drop(player)
            return
        if self.state == 'fall':
            self.flashTimer = max(0, self.flashTimer - 1)
            hitWall, onFloor = self.applyPhysics(room)
            if onFloor:
                self.state = 'walk'
            return
        super().update(room, player)

    def takeHit(self, damage, fromX):
        super().takeHit(damage, fromX)
        if self.state != 'walk':
            self.drop(None)

    def animationName(self):
        return self.state

    def draw(self, camera, stepCount):
        if self.state == 'hang':
            centerX = self.x + self.width / 2 - camera.x
            top = self.y - camera.y
            drawLine(centerX, top - 2, centerX, top + 2,
                     fill=HANGER_THREAD_COLOR, lineWidth=2)
        super().draw(camera, stepCount)


ENEMY_TYPES = {
    'd' : Dummy,
    'c' : Crawler,
    'w' : Wisp,
    'h' : Charger,
    'n' : Hanger,
}

def makeEnemy(char, col, row):
    """Create an enemy at its spawn tile."""
    enemyClass = ENEMY_TYPES[char]
    # The marker selects the enemy class, such as Crawler.
    enemy = enemyClass(0, 0)

    enemy.x = col * TILE + (TILE - enemy.width) / 2
    enemy.y = (row + 1) * TILE - enemy.height
    if isinstance(enemy, Hanger):
        enemy.hangFromCeiling()
    return enemy


