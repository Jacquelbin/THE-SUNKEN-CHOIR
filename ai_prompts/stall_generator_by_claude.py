"""Generate the merchant's stall: one background image drawn behind the merchant.

48 x 40 pixels, scaled 2x to 96 x 80 (3 tiles wide, 2.5 tiles tall).
The middle 16 columns are left open for the merchant to stand in.

Reuses PALETTE, blank, toImage (sprite_generator_by_claude.py) and
line, setPixel (boss_sprite_generator_by_claude.py).

Run:  python3 make_stall.py OUTPUT_FOLDER
"""
import os
import sys
from make_sprites import PALETTE, blank, toImage
from make_boss import line, setPixel

# Extra colors only this image uses.
PALETTE['b'] = (112, 80, 56)     # wood
PALETTE['B'] = (70, 50, 40)      # wood shadow
PALETTE['c'] = (122, 60, 76)     # rug / awning cloth
PALETTE['C'] = (84, 40, 56)      # cloth shadow
PALETTE['y'] = (255, 236, 170)   # lantern flame core

W, H = 48, 40


def rect(canvas, left, top, width, height, ch):
    for r in range(top, top + height):
        for c in range(left, left + width):
            setPixel(canvas, c, r, ch)


def outlineRect(canvas, left, top, width, height, fill):
    rect(canvas, left, top, width, height, 'k')
    rect(canvas, left + 1, top + 1, width - 2, height - 2, fill)


def makeStall():
    s = blank(W, H)

    # posts
    for left in (2, 43):
        rect(s, left, 6, 3, 34, 'k')
        rect(s, left + 1, 7, 1, 33, 'b')

    # awning: striped cloth with a scalloped edge
    rect(s, 0, 2, W, 6, 'k')
    for c in range(1, W - 1):
        stripe = 'c' if (c // 4) % 2 == 0 else 'p'
        shade = 'C' if stripe == 'c' else 'g'
        rect(s, c, 3, 1, 3, stripe)
        setPixel(s, c, 6, shade)
    for c in range(0, W, 4):                       # scallops hanging below
        rect(s, c + 1, 7, 2, 1, 'k')
        stripe = 'c' if (c // 4) % 2 == 0 else 'p'
        setPixel(s, c + 1, 7, stripe)
        setPixel(s, c + 2, 7, stripe)
        rect(s, c + 1, 8, 2, 1, 'k')
    rect(s, 0, 0, W, 2, '.')
    rect(s, 2, 1, W - 4, 1, 'k')                    # roof ridge
    rect(s, 3, 0, W - 6, 1, 'B')

    # hanging lantern on the left
    line(s, 10, 8, 10, 11, 'g')
    outlineRect(s, 8, 12, 5, 7, 'a')
    setPixel(s, 10, 14, 'y')
    setPixel(s, 10, 15, 'y')
    rect(s, 9, 12, 3, 1, 'g')
    rect(s, 9, 18, 3, 1, 'g')

    # hanging sign on the right with the note coin
    line(s, 34, 8, 34, 10, 'g')
    line(s, 40, 8, 40, 10, 'g')
    outlineRect(s, 32, 11, 11, 9, 'b')
    rect(s, 33, 18, 9, 1, 'B')
    coin = ['.kkk.', 'kaaak', 'kaAak', 'kaaak', '.kkk.']
    for r, row in enumerate(coin):
        for c, ch in enumerate(row):
            if ch != '.':
                setPixel(s, 35 + c, 12 + r, ch)

    # rug on the floor, full width, with gold fringe
    rect(s, 1, 36, W - 2, 3, 'c')
    rect(s, 1, 39, W - 2, 1, 'C')
    for c in range(2, W - 2, 3):
        setPixel(s, c, 37, 'C')
    for c in range(1, W - 1, 2):
        setPixel(s, c, 35, 'a')

    # left wares: a sack and a jar
    sack = ['..kk..', '.kAAk.', 'kAaaAk', 'kAaaAk', 'kAAAAk', '.kkkk.']
    for r, row in enumerate(sack):
        for c, ch in enumerate(row):
            if ch != '.':
                setPixel(s, 5 + c, 30 + r, ch)
    jar = ['.kk.', 'kggk', 'kpgk', 'kggk', 'kGGk']
    for r, row in enumerate(jar):
        for c, ch in enumerate(row):
            if ch != '.':
                setPixel(s, 11 + c, 31 + r, ch)

    # right wares: a small crate with a mask shard and a vial on top
    outlineRect(s, 34, 29, 8, 7, 'b')
    line(s, 35, 30, 40, 34, 'B')
    vial = ['.k.', 'kwk', 'krk', 'kkk']
    for r, row in enumerate(vial):
        for c, ch in enumerate(row):
            if ch != '.':
                setPixel(s, 35 + c, 25 + r, ch)
    shard = ['.kk.', 'kPPk', 'kPpk', '.kk.']
    for r, row in enumerate(shard):
        for c, ch in enumerate(row):
            if ch != '.':
                setPixel(s, 39 + c, 25 + r, ch)
    return s


if __name__ == '__main__':
    folder = sys.argv[1] if len(sys.argv) > 1 else 'shopout'
    os.makedirs(folder, exist_ok=True)
    toImage(makeStall()).save(os.path.join(folder, 'stall.png'))
    print('saved', os.path.join(folder, 'stall.png'))
