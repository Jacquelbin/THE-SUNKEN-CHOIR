from cmu_graphics import drawRect
from constants import PLAYER_WIDTH, PLAYER_HEIGHT, PLAYER_COLOR
from constants import GRAVITY, MAX_FALL_SPEED
from collision import moveAndCollideY
from constants import RUN_SPEED, STOP_FRICTION, STOP_THRESHOLD
from collision import moveAndCollideX, moveAndCollideY
from constants import JUMP_SPEED, JUMP_CUT, COYOTE_FRAMES, JUMP_BUFFER_FRAMES

class Player:
    def __init__(self, x, y):
        """Create a player whose top-left corner is at pixel (x, y)."""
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

    def draw(self, camera):
        """here player's a pale rect"""
        screenX = self.x - camera.x
        screenY = self.y - camera.y
        drawRect(screenX, screenY, self.width, self.height, fill=PLAYER_COLOR)

    def update(self, room):
        """Remember whether the player was grounded before moving, """
        """then check if a recent jump press can trigger a jump."""
        wasOnGround = self.onGround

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
    
    def pressJump(self):
        self.jumpHeld = True
        self.jumpBufferTimer = JUMP_BUFFER_FRAMES
    
    def releaseJump(self):
        self.jumpHeld = False
        if self.vy < 0:
            self.vy *= JUMP_CUT
    
    def startJump(self):
        self.vy = -JUMP_SPEED
        if not self.jumpHeld:
            self.vy *= JUMP_CUT
        """This is where you get that 'texture' from small jump's"""

        self.onGround = False
        self.coyoteTimer = 0
        self.jumpBufferTimer = 0
