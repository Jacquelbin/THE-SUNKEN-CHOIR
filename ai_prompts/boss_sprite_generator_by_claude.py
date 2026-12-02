"""Generate the Choirmaster boss sprites and its attack effects.

Same idea as make_sprites.py: every pose is a grid of characters, one per
pixel, colored from PALETTE and scaled up 2x with nearest-neighbor resizing.
Instead of typing every row by hand, each pose is built from simple pieces
(a robe trapezoid, a hood, lines for arms and the baton) so all poses stay
consistent.

Run:  python3 make_boss.py OUTPUT_FOLDER
"""
import sys
import os
from PIL import Image
from make_sprites import PALETTE, blank, stamp, toImage, flashVersion

PALETTE.update({
    'v': (74, 52, 78),      # robe
    'V': (48, 34, 54),      # robe shadow
    'e': (255, 120, 110),   # glowing eyes (phase 1)
})

WIDTH = 26
HEIGHT = 40
CENTER = 12


# ---------------------------------------------------------------- pieces
def setPixel(canvas, col, row, ch):
    if 0 <= row < len(canvas) and 0 <= col < len(canvas[0]):
        canvas[row][col] = ch


def line(canvas, c0, r0, c1, r1, ch):
    """Bresenham line between two pixels."""
    dc, dr = abs(c1 - c0), -abs(r1 - r0)
    sc = 1 if c0 < c1 else -1
    sr = 1 if r0 < r1 else -1
    err = dc + dr
    while True:
        setPixel(canvas, c0, r0, ch)
        if c0 == c1 and r0 == r1:
            return
        e2 = 2 * err
        if e2 >= dr:
            err += dr
            c0 += sc
        if e2 <= dc:
            err += dc
            r0 += sr


def robe(canvas, top, bottom, topHalf, bottomHalf, center=CENTER, sway=0):
    """A trapezoid robe with a dark outline, shaded back and gold front trim."""
    height = bottom - top
    for i in range(height + 1):
        row = top + i
        half = topHalf + (bottomHalf - topHalf) * i // max(1, height)
        shift = sway if i > height * 2 // 3 else 0
        left = center - half + shift
        right = center + half + shift
        for col in range(left, right + 1):
            if col in (left, right) or row == bottom:
                ch = 'k'
            elif col <= left + 2:
                ch = 'V'
            else:
                ch = 'v'
            setPixel(canvas, col, row, ch)
        setPixel(canvas, center + 2 + shift, row, 'a' if row < bottom else 'k')
    for col in range(center - bottomHalf + 1 + sway, center + bottomHalf + sway):
        setPixel(canvas, col, bottom - 1, 'A')


HOOD_FORWARD = [
    '...kkkk...',
    '..kvvvvk..',
    '.kvvvvvvk.',
    'kvvvddddk.',
    'kvvdedede.',
    'kvvddddddk',
    'kvvvddddk.',
    '.kvvvvvvk.',
    'kaaaaaaaak',
]
HOOD_UP = [
    '...kddk...',
    '..kdeedk..',
    '.kvddddvk.',
    'kvvvvvvvvk',
    'kvvvvvvvvk',
    'kVvvvvvvvk',
    'kVvvvvvvk.',
    '.kvvvvvvk.',
    'kaaaaaaaak',
]
HOOD_DOWN = [
    '..........',
    '...kkkk...',
    '..kvvvvk..',
    '.kvvvvvvk.',
    'kvvvvvvvvk',
    'kvvvvvvvvk',
    'kvvddddvk.',
    '.kdeddedk.',
    'kaaaaaaaak',
]


def hood(canvas, kind, top, center=CENTER):
    rows = {'forward': HOOD_FORWARD, 'up': HOOD_UP, 'down': HOOD_DOWN}[kind]
    stamp(canvas, rows, center - 4, top)


def baton(canvas, c0, r0, c1, r1):
    """A pale baton from the hand (c0, r0) to a gold tip (c1, r1)."""
    line(canvas, c0, r0, c1, r1, 'P')
    setPixel(canvas, c1, r1, 'a')
    setPixel(canvas, c0, r0, 'p')


def arm(canvas, c0, r0, c1, r1):
    """A two-pixel sleeve in the robe color, ending in a pale hand."""
    line(canvas, c0, r0, c1, r1, 'v')
    line(canvas, c0 + 1, r0, c1 + 1, r1, 'v')
    setPixel(canvas, c1, r1, 'p')
    setPixel(canvas, c1 + 1, r1, 'p')


# ---------------------------------------------------------------- poses
def pose(name):
    c = blank(WIDTH, HEIGHT)
    if name in ('idle_0', 'idle_1'):
        sway = 0 if name == 'idle_0' else 1
        robe(c, 9, 39, 4, 10, sway=sway)
        hood(c, 'forward', 1)
        arm(c, 16, 14, 18, 21)
        baton(c, 18, 21, 23, 26)
    elif name == 'slamWindup':           # crouched, baton overhead
        robe(c, 15, 39, 5, 11)
        hood(c, 'forward', 7)
        arm(c, 15, 19, 18, 10)
        baton(c, 18, 10, 18, 1)
    elif name == 'slam':                 # baton driven into the floor
        robe(c, 11, 39, 5, 12)
        hood(c, 'down', 2)
        arm(c, 16, 16, 20, 26)
        baton(c, 20, 26, 25, 39)
    elif name == 'chargeWindup':         # leaning back, baton leveled
        robe(c, 9, 39, 4, 10, center=11)
        hood(c, 'forward', 1, center=10)
        arm(c, 14, 15, 19, 18)
        baton(c, 19, 18, 25, 18)
    elif name == 'charge':               # leaning into the charge
        robe(c, 11, 39, 4, 9, center=13, sway=-2)
        hood(c, 'forward', 3, center=15)
        arm(c, 18, 16, 21, 19)
        baton(c, 21, 19, 25, 19)
    elif name == 'singWindup':           # head thrown back
        robe(c, 9, 39, 4, 10)
        hood(c, 'up', 1)
        arm(c, 9, 13, 5, 17)
        arm(c, 16, 13, 20, 17)
    elif name == 'sing':                 # arms raised, baton high
        robe(c, 9, 39, 4, 11)
        hood(c, 'up', 1)
        arm(c, 8, 12, 3, 5)
        arm(c, 16, 12, 20, 5)
        baton(c, 20, 5, 22, 0)
    elif name == 'recover':              # slumped, baton dropped
        robe(c, 14, 39, 5, 11)
        hood(c, 'down', 6)
        arm(c, 16, 20, 18, 30)
        line(c, 14, 38, 24, 38, 'P')
        setPixel(c, 24, 38, 'a')
    elif name == 'defeat':               # collapsed into a pile of robe
        robe(c, 30, 39, 9, 12)
        hood(c, 'down', 26)
        line(c, 15, 38, 25, 37, 'P')
    return c


POSES = ['idle_0', 'idle_1', 'slamWindup', 'slam', 'chargeWindup', 'charge',
         'singWindup', 'sing', 'recover', 'defeat']

PHASE2_COLORS = {'a': 'q', 'A': 'r', 'e': 'P', 'v': 'R', 'V': 'k'}


def phase2Version(canvas):
    return [[PHASE2_COLORS.get(ch, ch) for ch in row] for row in canvas]


def saveBoth(canvas, folder, name):
    os.makedirs(folder, exist_ok=True)
    image = toImage(canvas)
    image.save(os.path.join(folder, f'{name}_r.png'))
    image.transpose(Image.FLIP_LEFT_RIGHT).save(os.path.join(folder, f'{name}_l.png'))


# ---------------------------------------------------------------- effects
SHOCKWAVE = [
    '.....kk.....',
    '...kkqqk....',
    '..kqqPPqk...',
    '.kqPPPPPqk..',
    'kqPPPPPPPqk.',
    'krrrrrrrrrk.',
]
NOTE = [
    '....kkk',
    '....kPk',
    '....kPk',
    '....kPk',
    '..kkkPk',
    '.kqqqPk',
    'kqqqqqk',
    'kqqqqk.',
    '.kkkk..',
]


def makeEffects(folder):
    os.makedirs(folder, exist_ok=True)
    wave = blank(12, 6)
    stamp(wave, SHOCKWAVE, 0, 0)
    toImage(wave).save(os.path.join(folder, 'shockwave_r.png'))
    toImage(wave).transpose(Image.FLIP_LEFT_RIGHT).save(os.path.join(folder, 'shockwave_l.png'))
    note = blank(7, 9)
    stamp(note, NOTE, 0, 0)
    toImage(note).save(os.path.join(folder, 'note.png'))


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else 'images'
    folder = os.path.join(out, 'boss')
    for name in POSES:
        canvas = pose(name)
        saveBoth(canvas, folder, name)
        saveBoth(flashVersion(canvas), folder, name + '_flash')
        saveBoth(phase2Version(canvas), folder, name + '_p2')
    makeEffects(folder)


if __name__ == '__main__':
    main()
