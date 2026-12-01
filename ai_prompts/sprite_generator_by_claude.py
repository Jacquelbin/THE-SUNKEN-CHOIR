"""Generate the pixel-art sprites for The Sunken Choir.

Every sprite is a small grid of characters. Each character is one pixel,
looked up in PALETTE. The grids are scaled up by SCALE with nearest-neighbor
resizing (so pixels stay crisp) and saved as transparent PNG files.

Run:  python3 make_sprites.py OUTPUT_FOLDER
"""
import sys
import os
from PIL import Image

SCALE = 2

# One character per pixel. '.' is transparent.
PALETTE = {
    'k': (14, 17, 28),      # outline (same as BACKGROUND_COLOR)
    'P': (226, 232, 242),   # pale (player)
    'p': (170, 180, 200),   # pale shadow
    'd': (30, 37, 56),      # dark face
    'a': (240, 190, 100),   # accent gold
    'A': (190, 135, 60),    # accent shadow
    'r': (210, 82, 96),     # danger
    'R': (150, 52, 70),     # danger shadow
    'q': (240, 130, 140),   # danger highlight
    'w': (255, 214, 218),   # wisp core
    'g': (92, 108, 140),    # rock edge (metal, posts)
    'G': (48, 58, 82),      # rock
}


# ---------------------------------------------------------------- helpers
def blank(width, height):
    return [['.'] * width for _ in range(height)]


def stamp(canvas, rows, left, top):
    """Copy rows onto the canvas; '.' in rows leaves the canvas unchanged."""
    for r, line in enumerate(rows):
        for c, ch in enumerate(line):
            if ch != '.':
                canvas[top + r][left + c] = ch


def toImage(canvas):
    height = len(canvas)
    width = len(canvas[0])
    image = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    for r in range(height):
        for c in range(width):
            ch = canvas[r][c]
            if ch != '.':
                image.putpixel((c, r), PALETTE[ch] + (255,))
    return image.resize((width * SCALE, height * SCALE), Image.NEAREST)


def flashVersion(canvas):
    """Every colored pixel becomes pale, keeping the dark outline."""
    return [[ch if ch in '.k' else 'P' for ch in row] for row in canvas]


def save(canvas, folder, name, withLeft=True, withFlash=False):
    os.makedirs(folder, exist_ok=True)
    versions = [('', canvas)]
    if withFlash:
        versions.append(('_flash', flashVersion(canvas)))
    for suffix, grid in versions:
        image = toImage(grid)
        if withLeft:
            image.save(os.path.join(folder, f'{name}{suffix}_r.png'))
            mirrored = image.transpose(Image.FLIP_LEFT_RIGHT)
            mirrored.save(os.path.join(folder, f'{name}{suffix}_l.png'))
        else:
            image.save(os.path.join(folder, f'{name}{suffix}.png'))


# ---------------------------------------------------------------- player
# 14 x 16 pixels, facing right. Built from a head, a body and legs.
HEAD = [
    '..kkkk...',
    '.kPPPPk..',
    'kPPPPPPk.',
    'kPPddddk.',
    'kPdPdPdk.',
    'kPPddddk.',
    '.kPPPPk..',
    'kaaaaaak.',
]
HEAD_HURT = HEAD[:4] + ['kPddddPk.'] + HEAD[5:]
BODY = [
    '.kPPPPPPk.',
    'kPPPPPPPPk',
    'kPPPPPPPpk',
    'kPPPPPPPpk',
    'kPPPPPPPpk',
    'kpPPPPPppk',
]
LEGS = {
    'idle':  ['..kPk.kPk.', '..kk..kk..'],
    'runA':  ['.kPk...kPk', 'kk......kk'],
    'runB':  ['...kPkPk..', '...kk.kk..'],
    'runC':  ['..kPk..kPk', '.kk....kk.'],
    'runD':  ['...kPkPk..', '....kkk...'],
    'jump':  ['..kPPPk...', '...kkk....'],
    'fall':  ['.kPk...kPk', '.k.......k'],
}
FLUTTER = ['.p', 'pp']               # cloak tip trailing behind while running
ARM = ['PPk', 'Pk']                  # sword arm while attacking
STREAK = ['pp.', '...', 'ppp']       # speed lines while dashing


def player(head=HEAD, headLeft=3, headTop=0, legs='idle',
           bodyLeft=2, flutter=False, arm=False, streak=False):
    canvas = blank(14, 16)
    stamp(canvas, BODY, bodyLeft, 8)
    stamp(canvas, head, headLeft, headTop)
    stamp(canvas, LEGS[legs], bodyLeft, 14)
    if flutter:
        stamp(canvas, FLUTTER, 1, 12)
    if arm:
        stamp(canvas, ARM, 11, 9)
    if streak:
        stamp(canvas, STREAK, 0, 9)
    return canvas


def makePlayer(out):
    folder = os.path.join(out, 'player')
    save(player(), folder, 'idle_0')
    breathing = player(headTop=1)          # head sinks one pixel
    save(breathing, folder, 'idle_1')
    for i, legs in enumerate(['runA', 'runB', 'runC', 'runD']):
        save(player(headLeft=4, legs=legs, flutter=True), folder, f'run_{i}')
    save(player(legs='jump'), folder, 'jump_0')
    save(player(legs='fall', headTop=1), folder, 'fall_0')
    save(player(headLeft=4, arm=True), folder, 'attack_0')
    save(player(head=HEAD_HURT, headLeft=1, legs='fall'), folder, 'hurt_0')
    save(player(headLeft=5, bodyLeft=3, legs='jump', streak=True),
         folder, 'dash_0')


# ---------------------------------------------------------------- crawler
# 14 x 9 pixels, facing right.
CRAWLER_SHELL = [
    '....kkkkk.....',
    '..kkrrrrrkk...',
    '.krrqrrrrrrk..',
    'krrqrrrrrrrrk.',
    'krrrrrrrrrrPk.',
    'kRRRRRRRRRRRk.',
    '.kRRRRRRRRRk..',
]
CRAWLER_LEGS = [
    ['.RR.R.R.R.RR..', '.R..R...R..R..'],
    ['..RR.R.R.RR...', '...R..R..R....'],
]


def makeCrawler(out):
    folder = os.path.join(out, 'crawler')
    for i, legs in enumerate(CRAWLER_LEGS):
        canvas = blank(14, 9)
        stamp(canvas, CRAWLER_SHELL, 0, 0)
        stamp(canvas, legs, 0, 7)
        save(canvas, folder, f'walk_{i}', withFlash=True)


# ---------------------------------------------------------------- wisp
# 14 x 10 pixels: a flame body with wings that flap in three positions.
WISP_BODY = [
    '...kkkk...',
    '..kqqqqk..',
    '.kqwwwwqk.',
    'kqwdwwdwqk',
    'kqwwwwwwqk',
    'kqqwwwwqqk',
    '.kqqqqqqk.',
    '..krrrrk..',
    '...krrk...',
    '....kk....',
]
WING_ROWS = [2, 4, 6]     # up, middle, down


def makeWisp(out):
    folder = os.path.join(out, 'wisp')
    for i, wingRow in enumerate(WING_ROWS):
        canvas = blank(14, 10)
        stamp(canvas, WISP_BODY, 2, 0)
        stamp(canvas, ['kR', 'RR'], 0, wingRow)
        stamp(canvas, ['Rk', 'RR'], 12, wingRow)
        save(canvas, folder, f'fly_{i}', withLeft=False, withFlash=True)


# ---------------------------------------------------------------- charger
# 14 x 13 pixels, facing right: a horned, tusked beast.
CHARGER_BODY = [
    '..........kk..',
    '.........kPk..',
    '....kkkkkPk...',
    '..kkrrrrrrkk..',
    '.krrrrrrrrrrk.',
    'krrqrrrrrrrPrk',
    'krrrrrrrrrrrrk',
    'kRrrrrrrrrrrPk',
    'kRRRRRRRRRRRPk',
    '.kRRRRRRRRRRk.',
]
CHARGER_DAZED = CHARGER_BODY[:5] + ['krrqrrrrrrkkrk'] + CHARGER_BODY[6:]
CHARGER_LEGS = {
    'walkA':  ['..kRk...kRk...', '..kRk...kRk...', '..kk....kk....'],
    'walkB':  ['...kRk.kRk....', '...kRk.kRk....', '...kk..kk.....'],
    'crouch': ['..............', '..kRRk.kRRk...', '..kkk..kkk....'],
    'charge': ['.kRk.....kRk..', 'kRk.......kRk.', 'kk.........kk.'],
}


def charger(body, legs, bodyTop=0):
    canvas = blank(14, 13)
    stamp(canvas, CHARGER_LEGS[legs], 0, 10)
    stamp(canvas, body, 0, bodyTop)
    return canvas


def makeCharger(out):
    folder = os.path.join(out, 'charger')
    save(charger(CHARGER_BODY, 'walkA'), folder, 'walk_0', withFlash=True)
    save(charger(CHARGER_BODY, 'walkB'), folder, 'walk_1', withFlash=True)
    save(charger(CHARGER_BODY, 'crouch', bodyTop=1), folder, 'windup_0',
         withFlash=True)
    save(charger(CHARGER_BODY, 'charge'), folder, 'charge_0', withFlash=True)
    save(charger(CHARGER_DAZED, 'walkA'), folder, 'recover_0', withFlash=True)


# ---------------------------------------------------------------- objects
LANTERN_TOP = ['...kk...', '..kAAk..', '.kA{}Ak.', '.kA{}Ak.',
               '.kA{}Ak.', '..kAAk..', '...kk...']
LANTERN_POST = ['...kgk..'] * 7 + ['..kggk..', '.kkGGkk.']


def makeObjects(out):
    folder = os.path.join(out, 'objects')
    for name, flame in [('lantern_unlit', 'dd'), ('lantern_lit', 'aP')]:
        top = [line.replace('{}', flame) for line in LANTERN_TOP]
        canvas = blank(8, 16)
        stamp(canvas, top, 0, 0)
        stamp(canvas, LANTERN_POST, 0, 7)
        save(canvas, folder, name, withLeft=False)

    handle = ['kk......', 'kak.....', '.kgk....', '..kgk...', '...kgk..']
    base = ['..kGGGk.', '.kkkkkkk']
    lever = blank(8, 8)
    stamp(lever, handle, 0, 0)
    stamp(lever, base, 0, 6)
    save(lever, folder, 'lever_up', withLeft=False)
    pulled = [row[::-1] for row in lever[:5]] + lever[5:]
    save(pulled, folder, 'lever_pulled', withLeft=False)

    dash = ['....kk....', '...kaak...', '..kaaaak..', '.kaaaaaak.',
            'kaPPPPPPak', 'kAPPPPPPAk', '.kAAAAAAk.', '..kAAAAk..',
            '...kAAk...', '....kk....']
    double = ['....kk....', '...kPPk...', '..kPaaPk..', '.kPaPPaPk.',
              'kaaPaaPaak', 'kAAAAAAAAk', '.kAAAAAAk.', '..kAAAAk..',
              '...kAAk...', '....kk....']
    save([list(r) for r in dash], folder, 'pickup_dash', withLeft=False)
    save([list(r) for r in double], folder, 'pickup_doubleJump',
         withLeft=False)


# ---------------------------------------------------------------- spikes
# One 16 x 16 tile with two teeth. The teeth fill the lower three quarters,
# so their tips stand above the (smaller) spike hitbox.
TOOTH = [
    '...q....',
    '...qk...',
    '..kqrk..',
    '..kqrk..',
    '..kqrRk.',
    '.kqrrRk.',
    '.kqrrRk.',
    '.kqrrRRk',
    'kqrrrRRk',
    'kqrrrRRk',
    'kRRRRRRk',
    'kkkkkkkk',
]


def makeSpikes(out):
    folder = os.path.join(out, 'objects')
    canvas = blank(16, 16)
    stamp(canvas, TOOTH, 0, 4)
    stamp(canvas, TOOTH, 8, 4)
    save(canvas, folder, 'spike', withLeft=False)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else 'images'
    makePlayer(out)
    makeCrawler(out)
    makeWisp(out)
    makeCharger(out)
    makeObjects(out)
    makeSpikes(out)


if __name__ == '__main__':
    main()
