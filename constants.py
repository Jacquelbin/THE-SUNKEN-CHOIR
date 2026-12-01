# Starting values for screen size, tile size and colors suggested by Claude (claude.ai); 
# the rest written and tuned by me.
from cmu_graphics import rgb # instead of *, only take what you use

SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 576
TILE = 32

BACKGROUND_COLOR = rgb(20, 24, 36)
ROCK_COLOR = rgb(60, 70, 95)

SOLID = '#'
AIR = '.'
SPIKE = '^'
SPIKE_IMAGE = 'images/objects/spike.png'
SPIKE_DAMAGE = 1
SPIKE_INSET = 5
DOOR_CHARS = 'A'
GATE = 'G'
LEVER = 'L'
BREAKABLE = '%'
SOLID_TILES = SOLID + GATE + BREAKABLE
WALL_HITS = 3
GATE_COLOR = rgb(139, 149, 163)
LEVER_COLOR = rgb(226, 155, 84)
CRACK_COLOR = rgb(40, 48, 67)
GATE_SLIDE_FRAMES = 12
LANTERN = 'B'
LANTERN_COLOR = rgb(255, 202, 90)
LANTERN_POST_COLOR = rgb(137, 119, 101)


PLAYER_WIDTH = 20
PLAYER_HEIGHT = 28
GRAVITY = 0.6
MAX_FALL_SPEED = 12
PLAYER_COLOR = rgb(225, 230, 240)
RUN_SPEED = 4
STOP_FRICTION = 0.5
STOP_THRESHOLD = 0.5
JUMP_SPEED = 12
JUMP_CUT = 0.4
COYOTE_FRAMES = 6
JUMP_BUFFER_FRAMES = 6
JUMP_KEYS = ('space', 'w', 'up')
CAMERA_SMOOTHING = 0.15

ATTACK_KEYS = ('j', 'x')
ATTACK_FRAMES = 8
ATTACK_COOLDOWN = 18
SLASH_WIDTH = 40
SLASH_HEIGHT = 28
SLASH_COLOR = rgb(175, 225, 255)

DUMMY_WIDTH = 24
DUMMY_HEIGHT = 32
DUMMY_COLOR = rgb(190, 35, 85)

PLAYER_DAMAGE = 1
DUMMY_HEALTH = 5

FLASH_FRAMES = 6
FLASH_COLOR = rgb(250, 250, 245)

ENEMY_KNOCKBACK_SPEED = 6
KNOCKBACK_FRICTION = 0.8
HIT_STOP_FRAMES = 5

MAX_MASKS = 5
CONTACT_DAMAGE = 1

INVINCIBLE_FRAMES = 60
BLINK_FRAMES = 4
HURT_KNOCKBACK_X = 5
HURT_KNOCKBACK_Y = 7
HURT_STUN_FRAMES = 12

SHAKE_FRAMES = 10
SHAKE_STRENGTH = 5
HURT_STOP_FRAMES = 6

ENEMY_CHARS = 'cdwh'
ENEMY_KNOCKBACK_FRAMES = 10

CRAWLER_WIDTH = 26
CRAWLER_HEIGHT = 18
CRAWLER_SPEED = 1.2
CRAWLER_HEALTH = 3
CRAWLER_COLOR = rgb(125, 170, 145)

# Here c is crawler and d is dummy, likewise of door A, representing a block in the map.

WISP_SIZE = 20
WISP_HEALTH = 2
WISP_COLOR = rgb(160, 205, 245)
WISP_ACCELERATION = 0.08
WISP_MAX_SPEED = 1.8
WISP_SIGHT_RANGE = 220
# wisp sight range's unit is in pixel, one block is 32 pixels,
# hence when the player walks around 7 blocks, the wisp will begin chasing

CHARGER_WIDTH = 28
CHARGER_HEIGHT = 26
CHARGER_HEALTH = 4
CHARGER_COLOR = rgb(195, 105, 65)

CHARGER_PATROL_SPEED = 0.8
CHARGER_CHARGE_SPEED = 7
CHARGER_SIGHT_RANGE = 260
CHARGER_SIGHT_HEIGHT = 40

WINDUP_FRAMES = 36
CHARGE_FRAMES = 50
RECOVER_FRAMES = 45

DASH_KEYS = ('k', 'c')
DASH_SPEED = 11
DASH_FRAMES = 12
UNLOCK_ALL_KEY = '1'
DASH_COOLDOWN = 24
# 11 x 12 = 132, hence when no obstacles, dash distance around 4

AIR_JUMPS = 1

PICKUP_CHARS = {'*': 'dash', '+': 'doubleJump'}

ABILITY_MESSAGES = {
    'dash': 'DASH learned: press K or C',
    'doubleJump': 'DOUBLE JUMP learned: press jump again in mid-air',
}

PICKUP_SIZE = 20
PICKUP_COLOR = rgb(255, 177, 95)
PICKUP_BOB = 4
PICKUP_FREEZE_FRAMES = 30

MESSAGE_FRAMES = 180
MESSAGE_FADE_FRAMES = 30
MESSAGE_COLOR = rgb(255, 235, 198)

ANIMATION_TICKS = {
    'idle': 30,
    'run': 6,
    'walk': 12,
    'fly': 8,
}

PLAYER_FRAME_COUNTS = {
    'idle': 2,
    'run': 4,
    'jump': 1,
    'fall': 1,
    'attack': 1,
    'hurt': 1,
    'dash': 1,
}

CRAWLER_FRAME_COUNTS = {'walk': 2}
WISP_FRAME_COUNTS = {'fly': 3}
CHARGER_FRAME_COUNTS = {
    'walk': 2,
    'windup': 1,
    'charge': 1,
    'recover': 1,
}
