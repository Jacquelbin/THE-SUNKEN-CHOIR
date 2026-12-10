from cmu_graphics import drawImage, drawOval
from collision import Box, moveAndCollideX, moveAndCollideY
from constants import (
    PLAYER_WIDTH, PLAYER_HEIGHT,
    GRAVITY, MAX_FALL_SPEED,
    RUN_SPEED, STOP_FRICTION, STOP_THRESHOLD,
    JUMP_SPEED, JUMP_CUT, COYOTE_FRAMES, JUMP_BUFFER_FRAMES,
    ATTACK_FRAMES, ATTACK_COOLDOWN, SLASH_WIDTH, SLASH_HEIGHT, SLASH_COLOR,
    SPIKE_DAMAGE, MAX_MASKS, INVINCIBLE_FRAMES, BLINK_FRAMES,
    HURT_KNOCKBACK_X, HURT_KNOCKBACK_Y, HURT_STUN_FRAMES,
    DASH_SPEED, DASH_FRAMES, AIR_JUMPS, DASH_COOLDOWN,
    ANIMATION_TICKS, PLAYER_DAMAGE,
    QUICK_WRIST_SCALE, LONG_NAIL_SCALE,
    LAND_DUST_SPEED, SWIFT_FEATHER_SCALE,
    WALL_SLIDE_SPEED, WALL_GRACE_FRAMES, WALL_JUMP_PUSH, WALL_JUMP_LOCK,
    WALL_JUMP_SPEED,
)
from math import ceil
from sprites import SPRITES, pickFrame

class Player:
    def __init__(self, x, y, abilities, upgrades):
        """Create a player whose top-left corner is at pixel (x, y)."""
        self.abilities = abilities
        self.upgrades = upgrades
        self.airJumpsLeft = 0
        self.dashTimer = 0
        self.dashCooldown = 0
        self.canDash = True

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

        self.masks = self.maxMasks()
        self.invincibleTimer = 0
        self.hurtTimer = 0

        # Things that happened this step, for sounds and particles in main.py
        # (added after submission by Claude).
        self.events = []

        # Wall slide and wall jump (Act II, added by Claude).
        self.wallDir = 0          # +1: wall on the right, -1: on the left
        self.wallTimer = 0        # steps since last pressing into a wall
        self.wallLockTimer = 0    # steps the kick off a wall ignores input
        self.wallSliding = False
    
    def damage(self):
        """Return the damage dealt by one slash."""
        if 'heavyNail' in self.upgrades:
            return PLAYER_DAMAGE + 1
        return PLAYER_DAMAGE
    
    def cooldownFrames(self):
        """Return the number of steps before the next swing can start."""
        if 'quickWrist' in self.upgrades:
            return int(ATTACK_COOLDOWN * QUICK_WRIST_SCALE)
        return ATTACK_COOLDOWN
    
    def slashWidth(self):
        """Return the horizontal reach of one slash in pixels."""
        if 'longNail' in self.upgrades:
            return SLASH_WIDTH * LONG_NAIL_SCALE
        return SLASH_WIDTH

    def dashCooldownFrames(self):
        """Return the steps between dashes (shorter with the Swift Feather)."""
        if 'swiftFeather' in self.upgrades:
            return int(DASH_COOLDOWN * SWIFT_FEATHER_SCALE)
        return DASH_COOLDOWN

    def maxMasks(self):
        """Return the player's current maximum number of masks."""
        if 'maskShard' in self.upgrades:
            return MAX_MASKS + 1
        return MAX_MASKS
    
    def animationName(self):
        """Choose the player's most important visible action."""
        if self.hurtTimer > 0:
            return 'hurt'
        if self.dashTimer > 0:
            return 'dash'
        if self.currentSlash is not None:
            return 'attack'
        if not self.onGround:
            if self.vy < 0:
                return 'jump'
            return 'fall'
        if self.vx != 0:
            return 'run'
        return 'idle'

    def draw(self, camera, stepCount):
        """Draw the current pose with its feet anchored to the hitbox."""
        blinkOff = (
            self.invincibleTimer > 0
            and (self.invincibleTimer // BLINK_FRAMES) % 2 == 1
        )

        if not blinkOff:
            animation = self.animationName()
            direction = 'r' if self.facing == 1 else 'l'
            frames = SPRITES['player'][animation][direction]
            ticks = ANIMATION_TICKS.get(animation, 1)
            path = pickFrame(frames, stepCount, ticks)

            centerX = self.x + self.width / 2 - camera.x
            bottom = self.y + self.height - camera.y
            drawImage(path, centerX, bottom, align='bottom')

        slash = self.currentSlash
        if slash is not None:
            drawOval(
                slash.x - camera.x, slash.y - camera.y,
                slash.width, slash.height,
                align='left-top', fill=SLASH_COLOR, opacity=55,
            )

    def update(self, room):
        # A buffered tap still produces a short jump.
        self.dashCooldown = max(0, self.dashCooldown - 1)
        self.invincibleTimer = max(0, self.invincibleTimer - 1)

        if self.dashTimer > 0:
            self.updateDash(room)
        else:
            self.updateMovement(room)

        self.jumpBufferTimer = max(0, self.jumpBufferTimer - 1)

        slash = None
        if self.attackTimer > 0:
            slash = self.slashBox()
            self.attackTimer -= 1

        self.attackCooldown = max(0, self.attackCooldown - 1)
        self.currentSlash = slash
        return slash

    def updateMovement(self, room):
        """Handle running, jumping, gravity, and landing."""
        wasOnGround = self.onGround

        if self.hurtTimer > 0:
            self.hurtTimer -= 1
        else:
            if self.jumpBufferTimer > 0 and self.coyoteTimer > 0:
                self.startJump()

            elif (self.jumpBufferTimer > 0
                and not self.onGround
                and 'wallJump' in self.abilities
                and self.wallTimer > 0):
                self.wallJump()
            
            elif (self.jumpBufferTimer > 0
                and not self.onGround
                and 'doubleJump' in self.abilities
                and self.airJumpsLeft > 0):
                self.startJump()
                self.airJumpsLeft -= 1
                self.events.append('airJump')
            
            if self.wallLockTimer > 0:
                self.wallLockTimer -= 1     # keep the kick's sideways speed

            elif self.inputDirection != 0:
                self.vx = self.inputDirection * RUN_SPEED
                self.facing = self.inputDirection
            
            else:
                self.vx *= STOP_FRICTION
                if abs(self.vx) < STOP_THRESHOLD:
                    self.vx = 0

        hitWall = moveAndCollideX(self, room, self.vx)
        pressingIntoWall = (hitWall and not self.onGround
                            and self.inputDirection != 0
                            and 'wallJump' in self.abilities)
        if pressingIntoWall:
            self.wallDir = self.inputDirection
            self.wallTimer = WALL_GRACE_FRAMES
        else:
            self.wallTimer = max(0, self.wallTimer - 1)

        self.vy = min(self.vy + GRAVITY, MAX_FALL_SPEED)
        self.wallSliding = pressingIntoWall and self.vy > 0
        if self.wallSliding:
            self.vy = min(self.vy, WALL_SLIDE_SPEED)
        fallSpeed = self.vy
        hit = moveAndCollideY(self, room, self.vy)
        self.onGround = (hit == 'floor')
        if self.onGround and not wasOnGround and fallSpeed > LAND_DUST_SPEED:
            self.events.append('land')

        if self.onGround:
            self.wallTimer = 0
            self.canDash = True
            self.airJumpsLeft = AIR_JUMPS
            self.coyoteTimer = COYOTE_FRAMES
            if self.jumpBufferTimer > 0:
                self.startJump()
        elif not wasOnGround:
            self.coyoteTimer = max(0, self.coyoteTimer - 1)

    
    def wallJump(self):
        """Kick away from the wall the player was sliding on."""
        self.events.append('jump')
        self.events.append('wallJump')
        self.vy = -WALL_JUMP_SPEED
        if not self.jumpHeld:
            self.vy *= JUMP_CUT
        self.vx = -self.wallDir * WALL_JUMP_PUSH
        self.facing = -self.wallDir
        self.wallLockTimer = WALL_JUMP_LOCK
        self.wallTimer = 0
        self.jumpBufferTimer = 0
        self.coyoteTimer = 0
        self.canDash = True
        self.airJumpsLeft = AIR_JUMPS

    def startDash(self):
        """Start a dash if the ability is unlocked and ready."""
        if 'dash' not in self.abilities or not self.canDash:
            return
        if self.hurtTimer > 0 or self.dashTimer > 0:
            return
        if self.dashCooldown > 0:
            return
        
        self.dashTimer = DASH_FRAMES
        self.dashCooldown = self.dashCooldownFrames()
        self.canDash = False
        self.events.append('dash')

    def updateDash(self, room):
        """Move horizontally for one dash step."""
        self.vx = self.facing * DASH_SPEED
        self.vy = 0
        hitWall = moveAndCollideX(self, room, self.vx)
        self.dashTimer -= 1

        feet = self.y + self.height
        right = ceil(self.x + self.width) - 1
        self.onGround = room.isSolidAt(self.x, feet) or room.isSolidAt(right, feet)

        if self.onGround:
            self.coyoteTimer = COYOTE_FRAMES
        else:
            self.coyoteTimer = max(0, self.coyoteTimer - 1)

        if hitWall or self.dashTimer == 0:
            self.dashTimer = 0
            self.vx = 0
            self.canDash = self.onGround
    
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
        self.events.append('jump')
        self.vy = -JUMP_SPEED
        # A released jump key makes a buffered jump a short hop.
        if not self.jumpHeld:
            self.vy *= JUMP_CUT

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
        self.attackCooldown = self.cooldownFrames()
        self.alreadyHit.clear()
        self.events.append('slash')
    
    def slashBox(self):
        """Return the slash rectangle in world coordinates."""
        width = self.slashWidth()

        if self.facing == 1:
            x = self.x + self.width
        else:
            x = self.x - width
        
        y = self.y + (self.height - SLASH_HEIGHT) / 2
        return Box(x, y, width, SLASH_HEIGHT)
    
    def takeDamage(self, amount, fromX):
        """Lose masks and start knockback if the player can be hurt."""
        if self.invincibleTimer > 0:
            return False
        
        self.dashTimer = 0
        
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
        self.dashTimer = 0
        self.canDash = True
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
