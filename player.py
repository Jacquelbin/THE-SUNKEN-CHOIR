from cmu_graphics import drawRect, drawOval
from collision import Box, moveAndCollideX, moveAndCollideY
from constants import (
    PLAYER_WIDTH, PLAYER_HEIGHT, PLAYER_COLOR,
    GRAVITY, MAX_FALL_SPEED,
    RUN_SPEED, STOP_FRICTION, STOP_THRESHOLD,
    JUMP_SPEED, JUMP_CUT, COYOTE_FRAMES, JUMP_BUFFER_FRAMES,
    ATTACK_FRAMES, ATTACK_COOLDOWN, SLASH_WIDTH, SLASH_HEIGHT, SLASH_COLOR,
    SPIKE_DAMAGE, MAX_MASKS, INVINCIBLE_FRAMES, BLINK_FRAMES,
    HURT_KNOCKBACK_X, HURT_KNOCKBACK_Y, HURT_STUN_FRAMES,
)

class Player:
    def __init__(self, x, y):
        """Create a player whose top-left corner is at pixel (x, y)."""
        self.safeX = x
        self.safeY = y
        self.x = x
        self.y = y
        self.width = PLAYER_WIDTH
        self.height = PLAYER_HEIGHT

        self.vx = 0
        self.vy = 0
        self.onGround = False

        self.inputDirection = 0
        self.facing = 1

        self.coyoteTimer = 0
        self.jumpBufferTimer = 0
        self.jumpHeld = False

        self.attackTimer = 0
        self.attackCooldown = 0
        self.alreadyHit = set()
        self.currentSlash = None

        self.masks = MAX_MASKS
        self.invincibleTimer = 0
        self.hurtTimer = 0

    def draw(self, camera):
        """Draw the player and the slash used for this frame's hit check."""
        screenX = self.x - camera.x
        screenY = self.y - camera.y
        blinkOff = (
            self.invincibleTimer > 0
            and (self.invincibleTimer // BLINK_FRAMES) % 2 == 1
        )
        if not blinkOff:
            drawRect(screenX, screenY, self.width, self.height, fill=PLAYER_COLOR)

        slash = self.currentSlash
        if slash is not None:
            drawOval(
                slash.x - camera.x, slash.y - camera.y,
                slash.width, slash.height,
                align='left-top', fill=SLASH_COLOR, opacity=55,
            )

    def update(self, room):
        # A buffered tap still produces a short jump.
        wasOnGround = self.onGround
        self.invincibleTimer = max(0, self.invincibleTimer - 1)

        if self.hurtTimer > 0:
            self.hurtTimer -= 1
        else:
            if self.jumpBufferTimer > 0 and self.coyoteTimer > 0:
                self.startJump()
            
            if self.inputDirection != 0:
                self.vx = self.inputDirection * RUN_SPEED
                self.facing = self.inputDirection
            
            else:
                self.vx *= STOP_FRICTION
                if abs(self.vx) < STOP_THRESHOLD:
                    self.vx = 0

        moveAndCollideX(self, room, self.vx)

        self.vy = min(self.vy + GRAVITY, MAX_FALL_SPEED)
        hit = moveAndCollideY(self, room, self.vy)
        self.onGround = (hit == 'floor')

        """Keep the full grace period on the step the player walks off a ledge."""
        if self.onGround:
            self.coyoteTimer = COYOTE_FRAMES
            if self.jumpBufferTimer > 0:
                self.startJump()
        elif not wasOnGround:
            self.coyoteTimer = max(0, self.coyoteTimer - 1)

        self.jumpBufferTimer = max(0, self.jumpBufferTimer - 1)
        slash = None
        if self.attackTimer > 0:
            slash = self.slashBox()
            self.attackTimer -= 1

        self.attackCooldown = max(0, self.attackCooldown - 1)
        self.currentSlash = slash
        return slash

    
    def pressJump(self):
        if self.hurtTimer > 0:
            return 
        self.jumpHeld = True
        self.jumpBufferTimer = JUMP_BUFFER_FRAMES
    
    def releaseJump(self):
        self.jumpHeld = False
        if self.vy < 0 and self.hurtTimer == 0:
            self.vy *= JUMP_CUT
    
    def startJump(self):
        self.vy = -JUMP_SPEED
        if not self.jumpHeld:
            self.vy *= JUMP_CUT
        """This is where you get that 'texture' from small jump's"""

        self.onGround = False
        self.coyoteTimer = 0
        self.jumpBufferTimer = 0
    
    def startAttack(self):
        """Start a fresh swing when the cooldown has expired."""
        if self.hurtTimer > 0:
            return
        if self.attackCooldown > 0:
            return

        self.attackTimer = ATTACK_FRAMES
        self.attackCooldown = ATTACK_COOLDOWN
        self.alreadyHit.clear()
    
    def slashBox(self):
        """Return the slash rectangle in world coordinates."""
        if self.facing == 1:
            x = self.x + self.width
        else:
            x = self.x - SLASH_WIDTH
        
        y = self.y + (self.height - SLASH_HEIGHT) / 2
        return Box(x, y, SLASH_WIDTH, SLASH_HEIGHT)
    
    def takeDamage(self, amount, fromX):
        """Lose masks and start knockback if the player can be hurt."""
        if self.invincibleTimer > 0:
            return False
        
        self.masks = max(0, self.masks - amount)
        self.invincibleTimer = INVINCIBLE_FRAMES
        self.hurtTimer = HURT_STUN_FRAMES

        centerX = self.x + self.width / 2
        if centerX < fromX:
            self.vx = -HURT_KNOCKBACK_X
        else:
            self.vx = HURT_KNOCKBACK_X
        self.vy = -HURT_KNOCKBACK_Y

        self.onGround = False
        self.coyoteTimer = 0
        self.jumpBufferTimer = 0
        return True
    
    def hitBySpike(self):
        """Return to safe ground even during post-hit invincibility."""
        self.masks = max(0, self.masks - SPIKE_DAMAGE)
        self.invincibleTimer = INVINCIBLE_FRAMES
        self.x, self.y = self.safeX, self.safeY
        self.vx = self.vy = 0
        self.hurtTimer = 0
        self.currentSlash = None
        self.attackTimer = 0
        self.jumpBufferTimer = 0
        self.onGround = True
        self.coyoteTimer = COYOTE_FRAMES

    def isDead(self):
        return self.masks == 0
