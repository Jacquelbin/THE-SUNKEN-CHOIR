from cmu_graphics import drawImage, drawRect, drawLabel
from constants import (
    MAX_MASKS, MESSAGE_COLOR, MESSAGE_FADE_FRAMES, SCREEN_WIDTH,
    MASK_FULL_IMAGE, MASK_EMPTY_IMAGE, NOTE_IMAGE, NOTE_SIZE,
    HUD_LEFT, HUD_TOP, HUD_MASK_SPACING, HUD_NOTES_Y,
    PORTRAIT_IMAGE, PORTRAIT_SIZE,
)

def drawHud(app):
    """Draw one mask for each health slot in screen coordinates."""
    for i in range(MAX_MASKS):
        path = MASK_FULL_IMAGE if i < app.player.masks else MASK_EMPTY_IMAGE
        x = HUD_LEFT + i * HUD_MASK_SPACING
        drawImage(path, x, HUD_TOP)

    drawImage(NOTE_IMAGE, HUD_LEFT, HUD_NOTES_Y, align='left')
    drawLabel(str(app.notes), HUD_LEFT + NOTE_SIZE + 6, HUD_NOTES_Y,
              align='left', size=16, fill=MESSAGE_COLOR)
    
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

def drawDialogue(app):
    dialogue = app.dialogue
    left = 40
    top = app.height - 132
    width = app.width - 2 * left
    height = 108

    drawRect(left, top, width, height, fill='black', opacity=90,
             border=MESSAGE_COLOR)
    drawImage(PORTRAIT_IMAGE, left + 20, top + 22,
              width=PORTRAIT_SIZE, height=PORTRAIT_SIZE)

    textX = left + 20 + PORTRAIT_SIZE + 20
    drawLabel('The Keeper', textX, top + 28,
              align='left', size=17, bold=True, fill='gold')
    drawLabel(dialogue.visibleText(), textX, top + 62,
              align='left', size=18, fill=MESSAGE_COLOR)

    if dialogue.isLineDone():
        drawLabel('▼', left + width - 24, top + height - 18,
                  size=15, fill='gold')
        