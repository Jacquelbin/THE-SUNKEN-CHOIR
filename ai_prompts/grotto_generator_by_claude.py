"""Generate the visual-pass art: tile top edges, two parallax background
layers, a lantern glow, and the training dummy.

Small sprites use the same character grids as the other generators.
The background layers are drawn with Pillow shapes at half size, then
scaled 2x with nearest-neighbor resizing so they match the pixel style.

Reuses PALETTE, blank, stamp, toImage, flashVersion from
sprite_generator_by_claude.py.

Run:  python3 make_grotto.py OUTPUT_FOLDER
"""
import os
import random
import sys
from PIL import Image, ImageDraw
from make_sprites import PALETTE, blank, stamp, toImage, flashVersion

# Colors only this art uses. 'R' matches ROCK_COLOR in constants.py exactly,
# so edge tiles blend into the plain rock rectangles below them.
PALETTE['R'] = (60, 70, 95)      # rock (= ROCK_COLOR)
PALETTE['D'] = (46, 54, 76)      # rock shadow
PALETTE['L'] = (82, 94, 124)     # rock highlight
PALETTE['m'] = (70, 106, 96)     # moss
PALETTE['M'] = (110, 150, 124)   # moss highlight
PALETTE['o'] = (206, 200, 180)   # bone
PALETTE['s'] = (150, 120, 84)    # straw
PALETTE['S'] = (104, 80, 58)     # straw shadow
PALETTE['b'] = (112, 80, 56)     # wood
PALETTE['B'] = (70, 50, 40)      # wood shadow

BACKGROUND = (20, 24, 36)        # = BACKGROUND_COLOR
FAR_1 = (27, 32, 47)
FAR_2 = (33, 39, 57)
NEAR_1 = (37, 44, 64)
NEAR_2 = (45, 53, 76)
LIGHT = (170, 190, 220)


# ------------------------------------------------------------ edge tiles
# 16 x 16 pixels each (32 x 32 in game). Row 0 is the surface.
EDGE_BASE = [
    '.mMm.MmmM.mmMm..',
    'mmmMmmmmmmMmmmMm',
    'mmRmmmRmmRmmmRmm',
    'LRmRLRRmRLRmRRLR',
    'RLRRRLRRRRLRRRRL',
    'RRRRRRRRRRRRRRRR',
    'RRRDRRRRRRRRDRRR',
    'RRRRRRRRRRRRRRRR',
    'RRRRRRRDRRRRRRRR',
    'RRRRRRRRRRRRRRRR',
    'RDRRRRRRRRRRRRDR',
    'RRRRRRRRRRRRRRRR',
    'RRRRRRRRRRDRRRRR',
    'RRRRRRRRRRRRRRRR',
    'RRRRDRRRRRRRRRRR',
    'RRRRRRRRRRRRRRRR',
]


def edgeVariants():
    """Three versions so long floors don't look repeated."""
    plain = [row for row in EDGE_BASE]

    bone = [list(row) for row in EDGE_BASE]       # a small bone in the moss
    for c in range(4, 10):
        bone[1][c] = 'o'
    bone[0][4] = bone[0][9] = 'o'
    bone[2][4] = bone[2][9] = 'o'
    bone = [''.join(row) for row in bone]

    root = [list(row) for row in EDGE_BASE]       # a root hanging into the rock
    for r, c in [(2, 11), (3, 11), (4, 12), (5, 12), (6, 13), (7, 13)]:
        root[r][c] = 'S'
    root[0] = list('.mMm.MmmMmmmMm..')
    root = [''.join(row) for row in root]
    return [plain, bone, root]


def makeEdges(folder):
    for i, rows in enumerate(edgeVariants()):
        canvas = blank(16, 16)
        stamp(canvas, rows, 0, 0)
        toImage(canvas).save(os.path.join(folder, f'edge_{i}.png'))


# ------------------------------------------------------------ dummy
# 12 x 16 pixels (24 x 32 in game = DUMMY_WIDTH x DUMMY_HEIGHT).
DUMMY = [
    '....kkkk....',
    '...kssssk...',
    '..ksSsSssk..',
    '..ksskssk...',
    '..kssssssk..',
    '...kSSSSk...',
    'kkkkkbbkkkkk',
    'kbbbbbbbbbbk',
    'kkkkkbbkkkkk',
    '....kbbk....',
    '....kbbk....',
    '....kbBk....',
    '....kbBk....',
    '...kbbBBk...',
    '..kbbbBBBk..',
    '..kkkkkkkk..',
]


def makeDummy(folder):
    canvas = blank(12, 16)
    stamp(canvas, DUMMY, 0, 0)
    toImage(canvas).save(os.path.join(folder, 'idle_0.png'))
    toImage(flashVersion(canvas)).save(os.path.join(folder, 'idle_0_flash.png'))


# ------------------------------------------------------------ glow
def makeGlow(folder, size=48, color=(240, 190, 100)):
    """Stepped rings of warm light, fading out (96 x 96 in game)."""
    image = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    center = size / 2
    for radius, alpha in [(24, 14), (18, 24), (12, 36), (7, 50)]:
        draw.ellipse([center - radius, center - radius,
                      center + radius, center + radius], fill=color + (alpha,))
    image = image.resize((size * 2, size * 2), Image.NEAREST)
    image.save(os.path.join(folder, 'glow.png'))


# ------------------------------------------------------------ parallax
W, H = 512, 288                  # half size; saved at 1024 x 576


def wrapPolygon(draw, points, fill):
    """Draw a shape, plus copies shifted by W so the layer tiles seamlessly."""
    for shift in (-W, 0, W):
        draw.polygon([(x + shift, y) for x, y in points], fill=fill)


def wrapRect(draw, box, fill):
    x0, y0, x1, y1 = box
    for shift in (-W, 0, W):
        draw.rectangle([x0 + shift, y0, x1 + shift, y1], fill=fill)


def makeFarLayer(folder):
    """Stalactites, distant rock spires and pale light shafts."""
    rng = random.Random(7)
    image = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    # light shafts from cracks in the ceiling (very faint)
    shafts = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    shaftDraw = ImageDraw.Draw(shafts)
    for x in (120, 360):
        for shift in (-W, 0, W):
            shaftDraw.polygon([(x + shift, 0), (x + 14 + shift, 0),
                               (x + 70 + shift, H), (x + 30 + shift, H)],
                              fill=LIGHT + (10,))
    image.alpha_composite(shafts)

    # ceiling band with stalactites
    wrapRect(draw, (0, 0, W, 10), FAR_2)
    x = 0
    while x < W:
        width = rng.randint(8, 22)
        length = rng.randint(14, 70)
        color = FAR_2 if rng.random() < 0.5 else FAR_1
        wrapPolygon(draw, [(x, 8), (x + width, 8),
                           (x + width // 2 + rng.randint(-3, 3), 8 + length)], color)
        x += width + rng.randint(4, 30)

    # distant spires and rubble along the bottom
    x = -10
    while x < W:
        width = rng.randint(24, 60)
        height = rng.randint(50, 150)
        wrapPolygon(draw, [(x, H), (x + width // 2 - 6, H - height),
                           (x + width // 2 + 6, H - height + 8), (x + width, H)], FAR_1)
        x += width - rng.randint(0, 14)
    wrapRect(draw, (0, H - 26, W, H), FAR_2)
    image.resize((W * 2, H * 2), Image.NEAREST).save(
        os.path.join(folder, 'far.png'))


def tombstone(draw, x, base, width, height, lean, fill, edge):
    top = base - height
    points = [(x, base), (x + lean, top + width // 2), (x + width // 2 + lean, top),
              (x + width + lean, top + width // 2), (x + width, base)]
    wrapPolygon(draw, points, edge)
    inner = [(px + (1 if px < x + width / 2 + lean else -1), py + 1) for px, py in points]
    wrapPolygon(draw, inner, fill)
    # a carved cross
    cx = x + width // 2 + lean // 2
    wrapRect(draw, (cx - 1, top + 8, cx, top + 18), edge)
    wrapRect(draw, (cx - 4, top + 11, cx + 3, top + 12), edge)


def makeNearLayer(folder):
    """Leaning tombstones, a broken statue and hanging chains."""
    image = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    base = H - 6

    # ground mound
    wrapPolygon(draw, [(0, H), (0, base - 4), (80, base - 10), (170, base - 2),
                       (260, base - 12), (380, base - 4), (W, base - 6), (W, H)], NEAR_1)

    # tombstones: x, width, height, lean
    for x, width, height, lean in [(30, 20, 34, -3), (62, 16, 26, 2), (150, 24, 42, 0),
                                   (215, 14, 22, 4), (300, 20, 30, -2), (420, 18, 36, 3),
                                   (450, 14, 20, -4)]:
        tombstone(draw, x, base, width, height, lean, NEAR_1, NEAR_2)

    # broken statue: a hooded figure missing its head-top, on a plinth
    sx = 340
    wrapRect(draw, (sx - 2, base - 16, sx + 34, base), NEAR_2)
    wrapRect(draw, (sx, base - 14, sx + 32, base), NEAR_1)
    wrapPolygon(draw, [(sx + 6, base - 16), (sx + 10, base - 70), (sx + 16, base - 84),
                       (sx + 24, base - 78), (sx + 22, base - 70), (sx + 28, base - 16)], NEAR_2)
    wrapPolygon(draw, [(sx + 8, base - 17), (sx + 12, base - 69), (sx + 17, base - 80),
                       (sx + 22, base - 75), (sx + 20, base - 68), (sx + 26, base - 17)], NEAR_1)
    wrapPolygon(draw, [(sx + 26, base - 60), (sx + 40, base - 46), (sx + 37, base - 43),
                       (sx + 24, base - 54)], NEAR_2)          # outstretched arm
    wrapRect(draw, (sx + 44, base - 4, sx + 52, base - 1), NEAR_2)   # fallen pieces
    wrapRect(draw, (sx + 56, base - 3, sx + 60, base - 1), NEAR_2)

    # hanging chains from the ceiling
    for cx, length in [(96, 120), (250, 80), (470, 150)]:
        for y in range(0, length, 6):
            if (y // 6) % 2 == 0:
                wrapRect(draw, (cx - 2, y, cx + 2, y + 4), NEAR_2)
                wrapRect(draw, (cx - 1, y + 1, cx + 1, y + 3), (0, 0, 0, 0))
            else:
                wrapRect(draw, (cx - 1, y, cx, y + 5), NEAR_2)
    # a cage hanging on the last chain
    wrapRect(draw, (462, 150, 478, 174), NEAR_2)
    wrapRect(draw, (464, 152, 476, 172), (0, 0, 0, 0))
    for bar in (467, 471, 474):
        wrapRect(draw, (bar, 152, bar, 172), NEAR_2)

    image.resize((W * 2, H * 2), Image.NEAREST).save(
        os.path.join(folder, 'near.png'))


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'grottoout'
    tiles = os.path.join(out, 'tiles')
    background = os.path.join(out, 'background')
    dummy = os.path.join(out, 'dummy')
    for folder in (tiles, background, dummy):
        os.makedirs(folder, exist_ok=True)
    makeEdges(tiles)
    makeFarLayer(background)
    makeNearLayer(background)
    makeGlow(background)
    makeDummy(dummy)
    print('saved to', out)
