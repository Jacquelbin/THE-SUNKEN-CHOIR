from cmu_graphics import drawOval
from constants import MAX_MASKS

def drawHud(app):
    """Draw one mask for each health slot in screen coordinates."""
    for i in range(MAX_MASKS):
        x = 24 + i * 26 # just some random division of one 'heart'.
        fill = 'white' if i < app.player.masks else None
        drawOval(x, 24, 18, 22, fill = fill, border = 'white')
        