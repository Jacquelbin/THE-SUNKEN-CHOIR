"""Generate the merchant, shop item icons, currency and HUD sprites.

Same method as the other generators: grids of characters (one per pixel),
colored from PALETTE, scaled 2x with nearest-neighbor resizing.

Run:  python3 make_shop.py OUTPUT_FOLDER
"""
import os
from PIL import Image
import sys
from make_sprites import PALETTE, blank, stamp, toImage
from make_boss import line, setPixel

# ---------------------------------------------------------------- merchant
# 16 x 20 pixels, facing right: a hunched keeper carrying a bell on its back.
MERCHANT = [
    '....kk..........',
    '...kaak.........',
    '..kaaaak........',
    '.kaaaaAk..kkk...',
    'kaaaaaAAkkgggk..',
    'kAAAAAAAkgggggk.',
    '.kkkkkkkkgddddgk',
    '...kAkggggdadadk',
    '..kgAggggggddddk',
    '..kggAgggggggk..',
    '.kgggAggggggggk.',
    '.kGggggggggggGk.',
    'kGgggggggggggGk.',
    'kGgggggggggggGk.',
    'kGgggggggggggGk.',
    'kGGgggggggggGGk.',
    'kGGgggggggggGGk.',
    '.kkGk....kGkk...',
    '..kk......kk....',
    '................',
]
PORTRAIT = [
    '................',
    '.....kkkkkk.....',
    '....kggggggk....',
    '...kggggggggk...',
    '..kggggggggggk..',
    '..kggddddddggk..',
    '.kggddddddddggk.',
    '.kgdddddddddddk.',
    '.kgddaddddaddgk.',
    '.kgddaadddaaddk.',
    '.kgddddddddddgk.',
    '..kgddddddddgk..',
    '..kgggddddgggk..',
    '.kGggggggggggGk.',
    'kGggggggggggggGk',
    'kkkkkkkkkkkkkkkk',
]


def saveImage(canvas, folder, name, mirror=False):
    os.makedirs(folder, exist_ok=True)
    image = toImage(canvas)
    if mirror:
        image.save(os.path.join(folder, f'{name}_r.png'))
        image.transpose(Image.FLIP_LEFT_RIGHT).save(os.path.join(folder, f'{name}_l.png'))
    else:
        image.save(os.path.join(folder, f'{name}.png'))


def makeMerchant(folder):
    idle0 = blank(16, 20)
    stamp(idle0, MERCHANT, 0, 0)
    saveImage(idle0, folder, 'merchant_idle_0', mirror=True)
    blinking = [row.replace('dadad', 'ddddd') for row in MERCHANT]
    idle1 = blank(16, 20)                         # second frame: eyes closed
    stamp(idle1, blinking, 0, 0)
    saveImage(idle1, folder, 'merchant_idle_1', mirror=True)
    portrait = blank(16, 16)
    stamp(portrait, PORTRAIT, 0, 0)
    saveImage(portrait, folder, 'merchant_portrait')


# ---------------------------------------------------------------- items
# Each icon is 16 x 16 pixels.
MASK_SHARD = [
    '................',
    '.....kkkk.......',
    '...kkPPPPk......',
    '..kPPPPPPPk.....',
    '.kPPPdddPPk.....',
    '.kPPdddddPk.....',
    'kPPPdddddPPk....',
    'kPPPPdddPPPk....',
    'kPPPPPPPPPpk....',
    '.kPPPPPPPpk.....',
    '.kpPPPPPppk..k..',
    '..kppppppk..kak.',
    '...kkkkkk....k..',
]
LANTERN_OIL = [
    '......kkkk......',
    '......kAAk......',
    '.....kkggkk.....',
    '......kggk......',
    '.....kppppk.....',
    '....kppPPppk....',
    '...kppPppppPk...',
    '...kpPppppppk...',
    '...kaaaaaaaak...',
    '...kaaaaaaAak...',
    '...kaaaaaaAak...',
    '...kAaaaaaAAk...',
    '....kAAAAAAk....',
    '.....kkkkkk.....',
]
ECHO_CHARM = [
    '.....kkkkkk.....',
    '....kaaaaaak....',
    '...kaAAAAAAak...',
    '..kaAAAAPPAAak..',
    '..kaAAAAPAPAak..',
    '..kaAAAAPAAAak..',
    '..kaAAAAPAAAak..',
    '..kaAAPPPAAAak..',
    '..kaAPPPPAAAak..',
    '..kaAAPPAAAAak..',
    '...kaAAAAAAak...',
    '....kaaaaaak....',
    '.....kkkkkk.....',
]


def blade(canvas, c0, r0, c1, r1):
    """A two-pixel blade: a bright edge and a shaded edge."""
    line(canvas, c0, r0, c1, r1, 'P')
    line(canvas, c0 + 1, r0, c1 + 1, r1, 'p')


def heavyNail():
    canvas = blank(16, 16)
    blade(canvas, 5, 10, 13, 2)
    line(canvas, 2, 9, 7, 14, 'A')            # crossguard
    line(canvas, 3, 9, 8, 14, 'a')
    line(canvas, 2, 13, 4, 11, 'g')           # grip
    setPixel(canvas, 1, 14, 'a')              # pommel
    return canvas


def longNail():
    canvas = blank(16, 16)
    line(canvas, 4, 7, 15, 7, 'P')
    line(canvas, 4, 8, 15, 8, 'p')
    line(canvas, 3, 5, 3, 10, 'a')            # crossguard
    line(canvas, 0, 7, 2, 7, 'g')             # grip
    line(canvas, 0, 8, 2, 8, 'g')
    return canvas


def quickWrist():
    canvas = blank(16, 16)
    for col in range(5, 13):                  # a gold band, seen at an angle
        setPixel(canvas, col, 5, 'a')
        setPixel(canvas, col, 10, 'A')
    for row in range(6, 10):
        setPixel(canvas, 4, row, 'a')
        setPixel(canvas, 13, row, 'A')
    for row, length in [(6, 3), (8, 4), (10, 2)]:   # speed lines
        line(canvas, 0, row, length - 1, row, 'p')
    return canvas


def fromRows(rows):
    canvas = blank(16, 16)
    stamp(canvas, rows, 0, 1)
    return canvas


ITEMS = {
    'mask_shard': lambda: fromRows(MASK_SHARD),
    'heavy_nail': heavyNail,
    'quick_wrist': quickWrist,
    'long_nail': longNail,
    'echo_charm': lambda: fromRows(
        [row.replace('A', 'p').replace('P', 'A') for row in ECHO_CHARM]),
    'lantern_oil': lambda: fromRows(LANTERN_OIL),
}

# ---------------------------------------------------------------- HUD
NOTE_COIN = [
    '..kkkk..',
    '.kaaPak.',
    'kaaaPAak',
    'kaaaPAak',
    'kaPPPAak',
    'kaPPAAak',
    '.kaaaak.',
    '..kkkk..',
]
MASK_FULL = [
    '..kkkkk..',
    '.kPPPPPk.',
    'kPPPPPPPk',
    'kPdPPPdPk',
    'kPddPddPk',
    'kPPPPPPPk',
    'kPPPPPPpk',
    '.kPPPPpk.',
    '.kpPPppk.',
    '..kpppk..',
    '...kkk...',
]
MASK_EMPTY = [row.replace('P', '.').replace('p', '.').replace('d', '.')
              .replace('k', 'g') for row in MASK_FULL]


def makeSmall(rows, folder, name):
    canvas = blank(len(rows[0]), len(rows))
    stamp(canvas, rows, 0, 0)
    saveImage(canvas, folder, name)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else 'images'
    makeMerchant(os.path.join(out, 'shop'))
    for name, make in ITEMS.items():
        saveImage(make(), os.path.join(out, 'items'), name)
    makeSmall(NOTE_COIN, os.path.join(out, 'hud'), 'note_coin')
    makeSmall(MASK_FULL, os.path.join(out, 'hud'), 'mask_full')
    makeSmall(MASK_EMPTY, os.path.join(out, 'hud'), 'mask_empty')


if __name__ == '__main__':
    main()
