from constants import AIR, SOLID, SPIKE, LANTERN, GATE, LEVER, BREAKABLE, CRUMBLE

START_COL = 3
START_ROW = 25

def makeRoom(cols, rows, platforms, markers, spikes=(), crumbles=()):
    """Build a room layout from platforms and tile markers."""
    layout = []

    for row in range(rows):
        if row == 0 or row == rows - 1:
            tiles = [SOLID] * cols
        else:
            tiles = [SOLID] + [AIR] * (cols - 2) + [SOLID]
        
        for platformRow, startCol, width in platforms:
            if row == platformRow:
                for col in range(startCol, startCol + width):
                    tiles[col] = SOLID
        
        for spikeRow, startCol, width in spikes:
            if row == spikeRow:
                tiles[startCol:startCol + width] = [SPIKE] * width

        # Crumbling platforms (added after submission by Claude).
        for crumbleRow, startCol, width in crumbles:
            if row == crumbleRow:
                tiles[startCol:startCol + width] = [CRUMBLE] * width

        for char, markerCol, markerRow in markers:
            if row == markerRow:
                tiles[markerCol] = char
        
        layout.append(''.join(tiles))

    return layout

GROTTO = makeRoom(
    cols=64, rows=27,
    platforms=[
        (24, 6, 5),
        (21, 13, 5),
        (18, 20, 5),
        (15, 27, 5),
        (12, 34, 5),
        (9, 41, 7),
        (3, 49, 15),
        (9, 0, 5),
    ],
    markers=[
        (LANTERN, START_COL, START_ROW),
        ('d', 5, 25),
        ('c', 16, 25),
        ('w', 29, 13),
        ('c', 22, 17),
        ('w', 45, 6),

        ('D', 0, 7), ('D', 0, 8),
        ('C', 63, 1), ('C', 63, 2),
        (LANTERN, 59, 2),
        ('A', 63, 24),
        ('A', 63, 25),
    ],
    spikes=[(25, 22, 3)],
)

HALL = makeRoom(
    cols=64, rows=18,
    platforms=[
        (13, 35, 29),
    ],
    markers=[
        ('A', 0, 15),
        ('A', 0, 16),

        (LANTERN, 4, 16),
        ('c', 12, 16),
        ('c', 30, 16),
        ('w', 26, 8),
        ('c', 52, 16),
        # added after submission (Claude): dart launchers and a Hanger
        ('v', 16, 0), ('v', 29, 0),
        ('n', 46, 14),
        (LEVER, 34, 16),

        (GATE, 40, 14),
        (GATE, 40, 15),
        (GATE, 40, 16),

        ('K', 63, 15),
        ('K', 63, 16),
    ],
    spikes=[(16, 20, 3)],
)

SHAFT = makeRoom(
    cols=32, rows=36,
    platforms=[
        (32, 5, 5),
        (29, 12, 5),
        (26, 5, 5),
        (23, 12, 5),
        (20, 6, 7),

        (17, 0, 10),
        (17, 18, 14),

        (14, 16, 3),
        (11, 19, 5),
        (8, 12, 5),
        (5, 19, 13),
    ],
    markers=[
        ('K', 0, 33),
        ('K', 0, 34),

        ('E', 0, 15),
        ('E', 0, 16),

        ('J', 31, 15),
        ('J', 31, 16),

        ('F', 31, 3), ('F', 31, 4),
        ('w', 12, 27),
        ('w', 22, 9),
        ('c', 9, 19),
        ('c', 20, 34),
        ('<', 31, 19),     # added after submission (Claude)
    ],
)

SHRINE = makeRoom(
    cols=32, rows=18,
    platforms=[
        (9, 28, 4),
    ],
    markers=[
        ('E', 31, 7),
        ('E', 31, 8),

        ('*', 22, 16),
        ('c', 27, 16),

        ('J', 0, 15),
        ('J', 0, 16),
    ],
    spikes=[(16, 11, 7)],
)

ALCOVE = makeRoom(
    cols=32, rows=18,
    platforms=[(16, 25, 5)],
    markers=[
        ('F', 0, 15), ('F', 0, 16),
        (LANTERN, 5, 16),
        ('c', 27, 15),
        ('n', 22, 1),      # added after submission (Claude)
        ('H', 31, 15), ('H', 31, 16),
    ],
    spikes=[(16, 12, 8)],
)

STEPS = makeRoom(
    cols=64, rows=27,
    platforms=[
        (23, 7, 5), (17, 21, 5),
        (11, 35, 7), (5, 43, 21),
        (22, 54, 10),
    ],
    # added after submission (Claude): these two steps crumble
    crumbles=[(20, 14, 5), (14, 28, 5)],
    markers=[
        ('H', 0, 24), ('H', 0, 25),
        ('m', 4, 25),
        ('h', 24, 25),
        ('w', 25, 12),
        ('c', 52, 4),
        ('+', 39, 10),
        (BREAKABLE, 54, 23), (BREAKABLE, 54, 24),
        (BREAKABLE, 54, 25), (LANTERN, 59, 25),
        ('D', 63, 3), ('D', 63, 4),
    ],
)

CHOIR_HALL = makeRoom(
    cols=32, rows=18,
    platforms=[],
    markers=[
        ('C', 0, 15), ('C', 0, 16),
        ('b', 21, 16),
        ('N', 31, 15), ('N', 31, 16),   # Act II door (Claude)
    ],
)


# ---------------------------------------------------------------------------
# Act II: The Drowned Organ (added by Claude, Dec 10, 2026)
# ---------------------------------------------------------------------------

def block(top, bottom, startCol, width):
    """Platform rows for a solid rectangle, from row top to row bottom."""
    return [(row, startCol, width) for row in range(top, bottom + 1)]


BELLOWS = makeRoom(
    cols=64, rows=18,
    platforms=[
        (11, 19, 16),               # low ceiling over the bell corridor
        (12, 54, 6),
    ] + block(14, 16, 35, 2),       # a short wall to hop over
    markers=[
        ('N', 0, 15), ('N', 0, 16),
        (LANTERN, 3, 16),
        ('n', 23, 12), ('n', 30, 12),
        ('v', 41, 0), ('v', 46, 0), ('v', 51, 0),
        ('w', 44, 7), ('w', 58, 5),
        ('h', 47, 16),
        ('~', 57, 11),
        ('P', 63, 15), ('P', 63, 16),
    ],
    spikes=[(16, 9, 7)],
    crumbles=[(14, 9, 3), (14, 13, 3)],
)

PIPE_SHAFT = makeRoom(
    cols=32, rows=40,
    # Two wall-jump chimneys: the first on the right (cols 27-30), the
    # second on the left (cols 1-4), joined by a low tunnel (rows 17-19).
    platforms=block(20, 33, 1, 26) + block(4, 16, 5, 26),
    markers=[
        ('P', 0, 37), ('P', 0, 38),
        (LANTERN, 3, 38),
        ('w', 12, 36), ('w', 20, 35),
        ('<', 31, 27),
        ('>', 0, 10),
        ('n', 14, 1),
        (LANTERN, 27, 3),
        ('Q', 31, 2), ('Q', 31, 3),
    ],
)

ORGAN_LOFT = makeRoom(
    cols=32, rows=18,
    platforms=[],
    markers=[
        ('Q', 0, 15), ('Q', 0, 16),
        ('o', 25, 12),
    ],
)

# Doors that stay sealed until something has happened in the world.
DOOR_REQUIREMENTS = {
    ('choirHall', 'N'): 'boss-defeated',
}

ROOMS = {
    'grotto': GROTTO,
    'hall': HALL,
    'shaft': SHAFT,
    'shrine': SHRINE,
    'alcove': ALCOVE,
    'steps': STEPS,
    'choirHall': CHOIR_HALL,
    'bellows': BELLOWS,
    'pipeShaft': PIPE_SHAFT,
    'organLoft': ORGAN_LOFT,
}

DOOR_LINKS = {
    ('grotto', 'A'): ('hall', 'A'),
    ('hall', 'A'): ('grotto', 'A'),

    ('hall', 'K'): ('shaft', 'K'),
    ('shaft', 'K'): ('hall', 'K'),

    ('shaft', 'E'): ('shrine', 'E'),
    ('shrine', 'E'): ('shaft', 'E'),

    ('shrine', 'J'): ('shaft', 'J'),
    ('shaft', 'J'): ('shrine', 'J'),
    ('shaft', 'F'): ('alcove', 'F'),
    ('alcove', 'F'): ('shaft', 'F'),
    ('alcove', 'H'): ('steps', 'H'),
    ('steps', 'H'): ('alcove', 'H'),
    ('steps', 'D'): ('grotto', 'D'),
    ('grotto', 'D'): ('steps', 'D'),
    ('grotto', 'C'): ('choirHall', 'C'),
    ('choirHall', 'C'): ('grotto', 'C'),

    ('choirHall', 'N'): ('bellows', 'N'),
    ('bellows', 'N'): ('choirHall', 'N'),
    ('bellows', 'P'): ('pipeShaft', 'P'),
    ('pipeShaft', 'P'): ('bellows', 'P'),
    ('pipeShaft', 'Q'): ('organLoft', 'Q'),
    ('organLoft', 'Q'): ('pipeShaft', 'Q'),
}
