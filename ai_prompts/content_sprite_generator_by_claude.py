"""Generate sprites for the post-submission content: the Hanger enemy,
dart launchers and darts, crumbling platforms, and the Swift Feather icon.

Same method as sprite_generator_by_claude.py (whose helpers it imports):
character grids -> palette -> PNG, scaled 2x, mirrored for left-facing.
Written by Claude (Anthropic) after the course submission.

Run from this folder:  python3 content_sprite_generator_by_claude.py OUTPUT_FOLDER
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite_generator_by_claude import PALETTE, blank, stamp, save

PALETTE['v'] = (150, 122, 205)   # bell violet
PALETTE['V'] = (98, 78, 150)     # bell shadow
PALETTE['o'] = (60, 70, 95)      # = ROCK_COLOR
PALETTE['O'] = (46, 54, 76)      # rock shadow
PALETTE['L'] = (82, 94, 124)     # rock highlight
PALETTE['m'] = (70, 106, 96)     # moss
PALETTE['b'] = (150, 118, 80)    # wood / feather quill
PALETTE['f'] = (205, 230, 255)   # feather
PALETTE['F'] = (140, 175, 215)   # feather shadow

# ---------------------------------------------------------------- Hanger
# 11 x 10 pixels: a living bell that hangs from the ceiling by its handle.
BELL_TOP = [
    '....kkk....',
    '...kAaAk...',
    '..kkvvvkk..',
    '.kvvvvvvvk.',
    '.kvvvvvvVk.',
    'kvvvvvvvvVk',
]
EYES_SHUT = ['kvkkvvkkvVk']
EYES_OPEN = ['kvwdvvwdvVk']
BELL_RIM = ['kVVVVVVVVVk', '.kkkkkkkkk.']
CLAPPER_HANG = ['.....k.....', '....kak....']
MOUTH_FALL = ['....krk....', '...krRrk...']
LEGS = [
    ['..k.k..k.k.', '.k..k..k..k'],
    ['.k..k..k..k', '..k.k..k.k.'],
]


def bell(eyes, bottom):
    canvas = blank(11, 11)
    stamp(canvas, BELL_TOP, 0, 0)
    stamp(canvas, eyes, 0, 6)
    stamp(canvas, BELL_RIM, 0, 7)
    stamp(canvas, bottom, 0, 9)
    return canvas


def makeHanger(out):
    folder = os.path.join(out, 'hanger')
    save(bell(EYES_SHUT, CLAPPER_HANG), folder, 'hang_0', withFlash=True)
    save(bell(EYES_OPEN, MOUTH_FALL), folder, 'fall_0', withFlash=True)
    for i, legs in enumerate(LEGS):
        save(bell(EYES_OPEN, legs), folder, f'walk_{i}', withFlash=True)


# ---------------------------------------------------------------- traps
# 16 x 16 launcher block, a carved face whose mouth points right.
LAUNCHER = [
    'oooooooooooooooo',
    'oLLLLLLLLLLLLLLo',
    'oLooooooooooooOo',
    'oLoggggggggggoOo',
    'oLogGGGGGGGGgoOo',
    'oLogGkkGGGGGgoOo',
    'oLogGkkGGGaagoOo',
    'oLogGGGGGakkakOo',
    'oLogGGGGGakkakOo',
    'oLogGkkGGGaagoOo',
    'oLogGkkGGGGGgoOo',
    'oLogGGGGGGGGgoOo',
    'oLoggggggggggoOo',
    'oLooooooooooooOo',
    'oOOOOOOOOOOOOOOo',
    'oooooooooooooooo',
]
DART = ['kkkkkk..', 'baaaaaak', 'kkkkkk..']


def rotateDown(rows):
    """Turn a right-facing grid so it faces down."""
    height, width = len(rows), len(rows[0])
    return [''.join(rows[height - 1 - r][c] for r in range(height))
            for c in range(width)]


def makeTraps(out):
    folder = os.path.join(out, 'objects')
    save([list(r) for r in LAUNCHER], folder, 'launcher')            # _r and _l
    save([list(r) for r in rotateDown(LAUNCHER)], folder, 'launcher_d', withLeft=False)
    save([list(r) for r in DART], folder, 'dart')
    save([list(r) for r in rotateDown(DART)], folder, 'dart_d', withLeft=False)


# 16 x 16 crumbling slab: mossy top, a few cracks; the second one is breaking.
SLAB = [
    '.mmMmmmmMmmmmMm.',
    'mmmmmmmmmmmmmmmm',
    'LLLLLLLLLLLLLLLL',
    'oooooooooooooooo',
    'ooooooOoooooooOo',
    'oooooooooooooooo',
    'OOOOOOOOOOOOOOOO',
    'kkkkkkkkkkkkkkkk',
    '.oOo.....oOoo...',
    '..o.......Oo....',
]
CRACKS = [(3, 4), (4, 4), (4, 5), (5, 5), (3, 11), (4, 10), (5, 10), (5, 9),
          (3, 7), (4, 7)]
PALETTE['M'] = (110, 150, 124)


def makeCrumble(out):
    folder = os.path.join(out, 'tiles')
    canvas = blank(16, 16)
    stamp(canvas, SLAB, 0, 0)
    save(canvas, folder, 'crumble_0', withLeft=False)
    for r, c in CRACKS:
        canvas[r][c] = 'k'
    canvas[8] = list('....k...........')
    canvas[9] = list('.........k......')
    save(canvas, folder, 'crumble_1', withLeft=False)


# ---------------------------------------------------------------- icon
FEATHER = [
    '...........kk...',
    '..........kffk..',
    '.........kfffk..',
    '........kffffk..',
    '.......kfffFk...',
    '......kfffFfk...',
    '.....kfffFffk...',
    '....kfffFfffk...',
    '...kfffFfffk....',
    '...kffFfffk.....',
    '..kfFFfffk......',
    '..kFffffk.......',
    '.kbkkkkk........',
    '.kbk............',
    'kbk.............',
    'kk..............',
]


def makeIcon(out):
    canvas = blank(16, 16)
    stamp(canvas, FEATHER, 0, 0)
    save(canvas, os.path.join(out, 'items'), 'swift_feather', withLeft=False)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'images'
    makeHanger(out)
    makeTraps(out)
    makeCrumble(out)
    makeIcon(out)
    print('saved to', out)
