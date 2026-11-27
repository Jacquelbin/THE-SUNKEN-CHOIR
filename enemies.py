from cmu_graphics import drawRect, drawLabel
from collision import moveAndCollideX, moveAndCollideY
from constants import (
    DUMMY_WIDTH, DUMMY_HEIGHT, DUMMY_COLOR, DUMMY_HEALTH,
    FLASH_FRAMES, FLASH_COLOR, ENEMY_KNOCKBACK_SPEED,
    KNOCKBACK_FRICTION, STOP_THRESHOLD, GRAVITY, MAX_FALL_SPEED,
)


class Enemy:
    def __init__(self, x, y, width, height, health, color):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.health = health
        self.color = color

        self.vx = 0
        self.vy = 0
        self.flashTimer = 0

    def takeHit(self, damage, fromX):
        """Lose health and move away from the attacker's center."""
        self.health = max(0, self.health - damage)
        self.flashTimer = FLASH_FRAMES

        centerX = self.x + self.width / 2
        if fromX < centerX:
            self.vx = ENEMY_KNOCKBACK_SPEED
        else:
            self.vx = -ENEMY_KNOCKBACK_SPEED

    def update(self, room):
        """Advance the hit flash and move the enemy one step."""
        self.flashTimer = max(0, self.flashTimer - 1)
        self.applyPhysics(room)

    def applyPhysics(self, room):
        """Apply friction, gravity, and tile collisions."""
        self.vx *= KNOCKBACK_FRICTION
        if abs(self.vx) < STOP_THRESHOLD:
            self.vx = 0
        moveAndCollideX(self, room, self.vx)

        self.vy = min(self.vy + GRAVITY, MAX_FALL_SPEED)
        moveAndCollideY(self, room, self.vy)
        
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
                         DUMMY_HEALTH, DUMMY_COLOR)
