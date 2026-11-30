from cmu_graphics import drawOval, drawRect, drawLabel
from constants import MAX_MASKS, MESSAGE_COLOR, MESSAGE_FADE_FRAMES

def drawHud(app):
    """Draw one mask for each health slot in screen coordinates."""
    for i in range(MAX_MASKS):
        x = 24 + i * 26 # just some random division of one 'heart'.
        fill = 'white' if i < app.player.masks else None
        drawOval(x, 24, 18, 22, fill = fill, border = 'white')
    
    if app.messageTimer > 0:
        opacity = min(100, 100 * app.messageTimer / MESSAGE_FADE_FRAMES)
        x = app.width / 2
        y = app.height - 48

        drawRect(x, y, 520, 40, align = 'center', fill = 'black',
                opacity = opacity * 0.7)
        drawLabel(app.message, x, y, size = 18, fill = MESSAGE_COLOR,
                opacity = opacity)
        