from constants import AIR, SOLID

def makeRoom(cols, rows, platforms, markers):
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
        
        for char, markerCol, markerRow in markers:
            if row == markerRow:
                tiles[markerCol] = char
        
        layout.append(''.join(tiles))

    return layout

GROTTO = makeRoom(
    cols=64,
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
        ('A', 63, 24),
        ('A', 63, 25),
        ('d', 5, 25),
        ('c', 16, 25),
        ('c', 51, 4),
        ('w', 43, 6),
        
    ],
)

HALL = makeRoom(
    cols=32,
    rows=18,
    platforms=[
        (10, 21, 5),
        (13, 14, 5),
    ],
    markers=[
        ('A', 0, 15),
        ('A', 0, 16),
        ('c', 16, 16),
        ('h', 24, 16),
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
