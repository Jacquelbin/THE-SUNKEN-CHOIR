from constants import (
    PLAYER_FRAME_COUNTS, CRAWLER_FRAME_COUNTS,
    WISP_FRAME_COUNTS, CHARGER_FRAME_COUNTS, DUMMY_FRAME_COUNTS,
    HANGER_FRAME_COUNTS,
)


def spritePath(character, animation, frame, direction, flash):
    """Build the path for one character frame."""
    name = f'{animation}_{frame}'
    if flash:
        name += '_flash'
    if direction is not None:
        name += '_' + direction
    return f'images/{character}/{name}.png'


def loadSprites():
    """Group frame paths by character, animation, and direction."""
    countsByCharacter = {
        'player': PLAYER_FRAME_COUNTS,
        'crawler': CRAWLER_FRAME_COUNTS,
        'wisp': WISP_FRAME_COUNTS,
        'charger': CHARGER_FRAME_COUNTS,
        'dummy': DUMMY_FRAME_COUNTS,
        'hanger': HANGER_FRAME_COUNTS,
    }
    sprites = {}

    for character in countsByCharacter:
        sprites[character] = {}
        counts = countsByCharacter[character]

        directions = ('r', 'l')
        if character in ('wisp', 'dummy'):
            directions = (None,)

        flashes = (False, True)
        if character == 'player':
            flashes = (False,)

        for animation in counts:
            for flash in flashes:
                key = animation
                if flash:
                    key += '_flash'
                sprites[character][key] = {}

                for direction in directions:
                    frames = []
                    for frame in range(counts[animation]):
                        path = spritePath(character, animation, frame,
                                          direction, flash)
                        frames.append(path)
                    sprites[character][key][direction] = frames

    return sprites


def pickFrame(frames, stepCount, ticks):
    """Loop through the frames, holding each for the given number of steps."""
    return frames[(stepCount // ticks) % len(frames)]


SPRITES = loadSprites()