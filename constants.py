# Starting values for screen size, tile size and colors suggested by Claude (claude.ai); 
# the rest written and tuned by me.
from cmu_graphics import rgb # instead of *, only take what you use

SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 576
TILE = 32

BACKGROUND_COLOR = rgb(20, 24, 36)
ROCK_COLOR = rgb(60, 70, 95)
TEXT_COLOR = 'white'
OVERLAY_COLOR = 'black'
ACCENT_COLOR = 'gold'
BOSS_BAR_COLOR = 'crimson'
BOSS_BAR_TRACK_COLOR = 'dimGray'
NOTE_SHADOW_COLOR = 'salmon'
HITBOX_COLOR = 'lime'

SOLID = '#'
AIR = '.'
SPIKE = '^'
SPIKE_IMAGE = 'images/objects/spike.png'
SPIKE_DAMAGE = 1
SPIKE_INSET = 5
DOOR_CHARS = 'ACDEFHJK'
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
QUICK_WRIST_SCALE = 0.7
SLASH_WIDTH = 40
SLASH_WIDTH = 40
LONG_NAIL_SCALE = 1.5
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

ENEMY_CHARS = 'cdwhb'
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

BOSS_WIDTH = 36
BOSS_HEIGHT = 72
BOSS_HEALTH = 30
BOSS_CONTACT_DAMAGE = 1

BOSS_IDLE_FRAMES = 50
BOSS_WINDUP_FRAMES = 40
BOSS_ATTACK_FRAMES = 30
BOSS_RECOVER_FRAMES = 60

BOSS_ATTACKS = ('slam', 'charge', 'sing')

BOSS_LEAP_SPEED = 9
BOSS_CHARGE_SPEED = 12
BOSS_WAVE_SPEED = 6
BOSS_NOTE_SPEED = 7
BOSS_NOTE_SPACING = 3 * TILE
BOSS_PROJECTILE_DAMAGE = 1

BOSS_ROAR_FRAMES = 60
BOSS_DEFEAT_FRAMES = 120
BOSS_DEFEAT_STOP = 18
BOSS_SECOND_WAVE_DELAY = 20
BOSS_PHASE2_WAVE_HEIGHT = 88
BOSS_PHASE2_TIME_SCALE = 0.7

NOTE_IMAGE = 'images/hud/note_coin.png'
MASK_FULL_IMAGE = 'images/hud/mask_full.png'
MASK_EMPTY_IMAGE = 'images/hud/mask_empty.png'

NOTE_SIZE = 16
NOTE_POP_SPEED = 4
NOTE_MAGNET_RANGE = 80
NOTE_MAGNET_SPEED = 6
NOTE_POP_FRAMES = 8
WALL_CACHE_NOTES = 15

HUD_LEFT = 16
HUD_TOP = 13
HUD_MASK_SPACING = 26
HUD_NOTES_Y = 48

MERCHANT_MARKER = 'm'
MERCHANT_WIDTH = 32
MERCHANT_HEIGHT = 40
MERCHANT_IMAGE = 'images/shop/merchant_idle'
STALL_IMAGE = 'images/shop/stall.png'
TALK_RANGE = 48
TALK_KEYS = ('down', 's')

PORTRAIT_IMAGE = 'images/shop/merchant_portrait.png'
PORTRAIT_SIZE = 64
TYPE_SPEED = 1

MERCHANT_INTRO = [
    "Quiet feet. I almost missed you.",
    "Hear those notes when a creature falls?",
    "Bring them here. I take them in trade.",
]

MERCHANT_GREETING = [
    "Back again? Let me hear what you found.",
]

SHOP_PANEL_WIDTH = 720
SHOP_PANEL_HEIGHT = 360
MAX_OIL = 3

ECHO_SCALE = 1.5
OIL_HEAL = 2
USE_OIL_KEY = 'q'

EDGE_IMAGES = [
    'images/tiles/edge_0.png',  # Plain moss
    'images/tiles/edge_1.png',  # Bone
    'images/tiles/edge_2.png',  # Root
]

FAR_IMAGE = 'images/background/far.png'
NEAR_IMAGE = 'images/background/near.png'
BACKGROUND_WIDTH = 1024
FAR_FACTOR = 0.2
NEAR_FACTOR = 0.5
GLOW_IMAGE = 'images/background/glow.png'

DUMMY_FRAME_COUNTS = {'idle': 1}

MUSIC_FILE = 'sounds/grotto_theme.wav'

# ---------------------------------------------------------------------------
# Added after submission by Claude (Anthropic), Dec 6, 2026: game feel and
# new content. Everything above this line is the submitted version.
# ---------------------------------------------------------------------------

SFX_NAMES = ('slash', 'hit', 'jump', 'land', 'dash', 'hurt', 'enemy_die',
             'lantern', 'buy', 'pickup', 'dart', 'parry', 'crumble')
SFX_FOLDER = 'sounds/sfx'

MAX_PARTICLES = 160
DUST_COLOR = rgb(150, 150, 165)
SPARK_COLOR = rgb(255, 240, 200)
HURT_COLOR = rgb(235, 95, 110)
GOLD_COLOR = rgb(255, 205, 110)
DASH_TRAIL_COLOR = rgb(175, 225, 255)
ROCK_DEBRIS_COLOR = rgb(85, 96, 125)
LAND_DUST_SPEED = 5          # landing faster than this kicks up dust

FADE_FRAMES = 14             # fade-in after changing rooms
RESPAWN_FADE_FRAMES = 30
BOSS_FLASH_FRAMES = 24
FLASH_OVERLAY_COLOR = 'white'
SWIFT_FEATHER_SCALE = 0.5    # dash cooldown with the Swift Feather

# Dart launchers: '>' and '<' fire sideways from a wall, 'v' fires down
# from a ceiling. Launchers are solid like rock.
LAUNCHER_DIRECTIONS = {'>': (1, 0), '<': (-1, 0), 'v': (0, 1)}
LAUNCHER_IMAGES = {'>': 'images/objects/launcher_r.png',
                   '<': 'images/objects/launcher_l.png',
                   'v': 'images/objects/launcher_d.png'}
DART_IMAGES = {(1, 0): 'images/objects/dart_r.png',
               (-1, 0): 'images/objects/dart_l.png',
               (0, 1): 'images/objects/dart_d.png'}
DART_INTERVAL = 110          # steps between shots
DART_SPEED = 6
DART_LENGTH = 16
DART_THICKNESS = 6
DART_DAMAGE = 1

# Crumbling platforms: '=' tiles shake when stood on, fall, then return.
CRUMBLE = '='
CRUMBLE_IMAGES = ['images/tiles/crumble_0.png', 'images/tiles/crumble_1.png']
CRUMBLE_DELAY = 32           # steps of shaking before it falls
CRUMBLE_RETURN = 150         # steps before it comes back

SOLID_TILES = SOLID_TILES + ''.join(LAUNCHER_DIRECTIONS) + CRUMBLE

# The Hanger: a living bell on the ceiling that drops when you pass below.
HANGER_WIDTH = 20
HANGER_HEIGHT = 20
HANGER_HEALTH = 2
HANGER_COLOR = rgb(150, 122, 205)
HANGER_TRIGGER_X = 36        # pixels between centers that sets it off
HANGER_THREAD_COLOR = rgb(120, 110, 140)
HANGER_FRAME_COUNTS = {'hang': 1, 'fall': 1, 'walk': 2}
ENEMY_CHARS = ENEMY_CHARS + 'n'

# ---------------------------------------------------------------------------
# Act II: The Drowned Organ (added by Claude, Dec 10, 2026)
# ---------------------------------------------------------------------------
DOOR_CHARS = DOOR_CHARS + 'NPQ'
PICKUP_CHARS['~'] = 'wallJump'
ABILITY_MESSAGES['wallJump'] = 'WALL JUMP learned: jump while sliding down a wall'

# Wall slide and wall jump
WALL_SLIDE_SPEED = 2.2       # max fall speed while pressing into a wall
WALL_GRACE_FRAMES = 6        # a wall jump still works this long after leaving
WALL_JUMP_PUSH = 6           # sideways speed of the kick off the wall
WALL_JUMP_LOCK = 9           # steps the kick ignores left/right input
WALL_JUMP_SPEED = 11

# Boss rooms: which doors lock when the fight starts
ARENA_DOORS = {'choirHall': ['C', 'N'], 'organLoft': ['Q']}
BOSS_TITLES = {'choirmaster': 'THE CHOIRMASTER', 'organist': 'THE ORGANIST'}

# The Organist
ORGANIST_MARKER = 'o'
ENEMY_CHARS = ENEMY_CHARS + ORGANIST_MARKER
ORGANIST_WIDTH = 40
ORGANIST_HEIGHT = 56
ORGANIST_HEALTH = 36
ORGANIST_PERCH_COLS = (6, 25)      # tile columns it floats above
ORGANIST_HOVER_TILES = 3.4         # height of its feet above the floor
ORGANIST_IDLE_FRAMES = 45
ORGANIST_WINDUP_FRAMES = 42
ORGANIST_RECOVER_FRAMES = 50
ORGANIST_FADE_FRAMES = 24          # half of a teleport
ORGANIST_ATTACKS_PER_PERCH = 2
ORGANIST_PHASE2_TIME_SCALE = 0.75

PIPE_WIDTH = 28
PIPE_HEIGHT = 4 * TILE
PIPE_WARN_FRAMES = 40
PIPE_RISE_FRAMES = 8
PIPE_HOLD_FRAMES = 36
PIPE_COUNT = (3, 5)                # phase 1, phase 2
PIPE_COLOR = rgb(150, 160, 190)
PIPE_WARN_COLOR = rgb(255, 140, 150)

ORB_SIZE = 16
ORB_SPEED = 2.4
ORB_TURN = 0.07
ORB_LIFE = 260
ORB_COUNT = (3, 5)

BEAM_THICKNESS = 22
BEAM_WARN_FRAMES = 45
BEAM_ACTIVE_FRAMES = 26
BEAM_HEIGHTS = (0.6, 2.6)          # tiles above the floor: jump it / stay low
BEAM_COLOR = rgb(255, 225, 160)
BEAM_WARN_COLOR = rgb(255, 120, 120)

# World map (press M). Each room's box in map units (1 unit = 4 tiles).
MAP_LAYOUT = {
    'grotto':    (0, 12, 16, 7),
    'hall':      (16, 15, 16, 4.5),
    'choirHall': (16, 10, 8, 4.5),
    'shrine':    (24, 10, 8, 4.5),
    'shaft':     (32, 10, 8, 9),
    'alcove':    (40, 10, 8, 4.5),
    'steps':     (48, 10, 16, 7),
    'bellows':   (16, 5, 16, 4.5),
    'pipeShaft': (32, 0, 8, 10),
    'organLoft': (40, 0, 8, 4.5),
}
ROOM_TITLES = {
    'grotto': 'Grotto', 'hall': 'Hall', 'shaft': 'Shaft', 'shrine': 'Shrine',
    'alcove': 'Alcove', 'steps': 'Steps', 'choirHall': 'Choir Hall',
    'bellows': 'Bellows', 'pipeShaft': 'Pipe Shaft', 'organLoft': 'Organ Loft',
}
MAP_ROOM_COLOR = rgb(38, 46, 68)
MAP_CURRENT_COLOR = rgb(64, 76, 108)
MAP_LINK_COLOR = rgb(120, 130, 160)
MAP_BOSS_COLOR = rgb(225, 80, 95)
MAP_MERCHANT_COLOR = rgb(110, 200, 150)
