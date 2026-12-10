"""Generate Act II sprites: the Organist boss and the wall-jump pickup.

The Organist is built from filled shapes on a character grid, then a dark
outline is added around everything automatically. Variants: _flash (hit),
_p2 (phase 2 colors), and mirrored _l copies.
Written by Claude (Anthropic) after the course submission.

Run from this folder:  python3 act2_sprite_generator_by_claude.py OUTPUT_FOLDER
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite_generator_by_claude import PALETTE, blank, save

PALETTE['u'] = (72, 62, 122)     # robe
PALETTE['U'] = (46, 40, 84)      # robe shadow
PALETTE['x'] = (136, 52, 84)     # phase-2 robe
PALETTE['X'] = (88, 30, 56)      # phase-2 robe shadow
PALETTE['e'] = (255, 226, 140)   # glowing eyes

W, H = 20, 28


def fill(canvas, top, bottom, left, right, ch):
    for r in range(max(0, top), min(H, bottom + 1)):
        for c in range(max(0, left), min(W, right + 1)):
            canvas[r][c] = ch


def outline(canvas):
    """Add a dark outline around every colored pixel."""
    edges = []
    for r in range(H):
        for c in range(W):
            if canvas[r][c] != '.':
                continue
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                rr, cc = r + dr, c + dc
                if 0 <= rr < H and 0 <= cc < W and canvas[rr][cc] not in '.k':
                    edges.append((r, c))
                    break
    for r, c in edges:
        canvas[r][c] = 'k'


def pipes(canvas, drop=0, lean=0):
    for left, top in ((2, 5), (5, 3), (13, 3), (16, 5)):
        fill(canvas, top + drop, 13 + drop, left + lean, left + lean + 1, 'g')
        fill(canvas, top + drop, top + drop, left + lean, left + lean + 1, 'a')


def robe(canvas, drop=0, slump=0):
    widths = [(9, 6, 13), (12, 5, 14), (16, 5, 14), (19, 4, 15), (23, 3, 16)]
    previous = 9
    for row, left, right in widths:
        fill(canvas, previous + drop, row + drop, left - slump, right + slump, 'u')
        previous = row
    fill(canvas, 10 + drop, 23 + drop, 5 - slump, 6 - slump, 'U')      # shade
    fill(canvas, 10 + drop, 22 + drop, 10, 10, 'a')                    # trim
    for c in range(3 - slump, 17 + slump, 2):                          # hem
        fill(canvas, 24 + drop, 24 + drop, c, c, 'U')


def hood(canvas, drop=0, eyes='e'):
    fill(canvas, 3 + drop, 9 + drop, 7, 12, 'U')
    fill(canvas, 5 + drop, 8 + drop, 9, 12, 'P')
    fill(canvas, 6 + drop, 6 + drop, 10, 10, eyes)
    fill(canvas, 6 + drop, 6 + drop, 12, 12, eyes)


def arms(canvas, pose, drop=0):
    if pose == 'down':
        fill(canvas, 10 + drop, 17 + drop, 3, 4, 'U')
        fill(canvas, 10 + drop, 17 + drop, 15, 16, 'U')
        fill(canvas, 18 + drop, 19 + drop, 3, 4, 'P')
        fill(canvas, 18 + drop, 19 + drop, 15, 16, 'P')
    elif pose == 'up':
        for i in range(6):
            fill(canvas, 9 - i, 9 - i, 4 - i // 2, 5 - i // 2, 'U')
            fill(canvas, 9 - i, 9 - i, 14 + i // 2, 15 + i // 2, 'U')
        fill(canvas, 2, 3, 1, 2, 'P')
        fill(canvas, 2, 3, 17, 18, 'P')
    elif pose == 'forward':
        fill(canvas, 10, 17, 3, 4, 'U')
        fill(canvas, 18, 19, 3, 4, 'P')
        fill(canvas, 11, 12, 14, 17, 'U')
        fill(canvas, 11, 12, 18, 19, 'P')


def organist(pose):
    canvas = blank(W, H)
    if pose == 'defeat':
        pipes(canvas, drop=8, lean=1)
        robe(canvas, drop=4, slump=1)
        hood(canvas, drop=9, eyes='k')
        arms(canvas, 'down', drop=5)
    elif pose == 'tired':
        pipes(canvas, drop=1)
        robe(canvas, drop=1)
        hood(canvas, drop=3, eyes='a')
        arms(canvas, 'down', drop=3)
    else:
        pipes(canvas)
        robe(canvas)
        hood(canvas)
        if pose == 'cast':
            arms(canvas, 'up')
        elif pose == 'attack':
            arms(canvas, 'forward')
        else:
            arms(canvas, 'down')
            if pose == 'idle_1':
                for c in range(4, 17, 2):        # the hem sways
                    canvas[24][c] = 'U'
                    canvas[24][c - 1] = 'u' if canvas[24][c - 1] == 'U' else canvas[24][c - 1]
    outline(canvas)
    return canvas


def phaseTwo(canvas):
    swap = {'u': 'x', 'U': 'X'}
    return [[swap.get(ch, ch) for ch in row] for row in canvas]


def makeOrganist(out):
    folder = os.path.join(out, 'organist')
    for pose in ('idle_0', 'idle_1', 'cast', 'attack', 'tired', 'defeat'):
        canvas = organist(pose)
        save(canvas, folder, pose, withFlash=True)
        save(phaseTwo(canvas), folder, pose + '_p2')


def makePickup(out):
    wall = ['....kk....', '...kaak...', '..kgaaak..', '.kgPaaaak.',
            'kgPPPaaaak', 'kgPaaPaaAk', '.kgaaaPAk.', '..kgAAAk..',
            '...kAAk...', '....kk....']
    save([list(r) for r in wall], os.path.join(out, 'objects'),
         'pickup_wallJump', withLeft=False)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'images'
    makeOrganist(out)
    makePickup(out)
    print('saved to', out)
