from constants import AIR, SOLID, SPIKE, LANTERN, GATE, LEVER, BREAKABLE

START_COL = 3
START_ROW = 25

def makeRoom(cols, rows, platforms, markers, spikes=()):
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

        for char, markerCol, markerRow in markers:
            if row == markerRow:
                tiles[markerCol] = char
        
        layout.append(''.join(tiles))

    return layout

GROTTO = makeRoom(
    cols=64,
    spikes=[(25, 22, 3)],
    rows=27,
    platforms=[
        (23, 6, 5),
        (20, 13, 5),
        (17, 20, 5),
        (14, 27, 5),
        (11, 34, 5),
        (8, 41, 5),
        (5, 48, 7),
    ],
    markers=[
        (LANTERN, START_COL, START_ROW),
        ('A', 63, 24),
        ('A', 63, 25),
        ('d', 5, 25),
        ('c', 16, 25),
        ('c', 51, 4),
        (BREAKABLE, 36, 22),
        (BREAKABLE, 36, 23),
        (BREAKABLE, 36, 24),
        (BREAKABLE, 36, 25),
        ('w', 43, 6),
        ('*', 8, 22),
        
    ],
)

HALL = makeRoom(
    cols=32,
    spikes=[(16, 10, 2)],
    rows=18,
    platforms=[
        (10, 21, 5),
        (13, 14, 5),
    ],
    markers=[
        (LANTERN, 4, 16),
        (LEVER, 6, 16),
        (GATE, 20, 15),
        (GATE, 20, 16),
        ('A', 0, 15),
        ('A', 0, 16),
        ('c', 16, 16),
        ('h', 24, 16),
        ('+', 8, 16),
    ],
)

ROOMS = {
    'grotto': GROTTO,
    'hall': HALL,
}

DOOR_LINKS = {
    ('grotto', 'A'): ('hall', 'A'),
    ('hall', 'A'): ('grotto', 'A'),
}
