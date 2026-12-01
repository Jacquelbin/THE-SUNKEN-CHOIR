from cmu_graphics import drawOval, drawRect, drawLabel
from constants import MAX_MASKS, MESSAGE_COLOR, MESSAGE_FADE_FRAMES, SCREEN_WIDTH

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

def drawBossBar(boss):
    """Draw the boss's remaining health in screen coordinates."""
    width = 360
    left = (SCREEN_WIDTH - width) / 2

    drawLabel('THE CHOIRMASTER', SCREEN_WIDTH / 2, 22,
              fill='white', size=16)
    drawRect(left, 38, width, 10, fill='dimGray')

    if boss.health > 0:
        remainingWidth = width * boss.health / boss.maxHealth
        drawRect(left, 38, remainingWidth, 10, fill='crimson')
        