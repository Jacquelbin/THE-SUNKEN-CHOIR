from constants import AIR, SOLID

def makeRoom(cols, rows, platforms, doors):
    """Build a room layout from platforms and door coordinates."""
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
        
        for letter, doorCol, doorRow in doors:
            if row == doorRow:
                tiles[doorCol] = letter
        
        layout.append(''.join(tiles))

    return layout
    """That classic dictionary update method, here replaced with platforms and air"""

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
    doors=[
        ('A', 63, 24),
        ('A', 63, 25),
    ],
)

HALL = makeRoom(
    cols=32,
    rows=18,
    platforms=[
        (10, 21, 5),
        (13, 14, 5),
    ],
    doors=[
        ('A', 0, 15),
        ('A', 0, 16),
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
