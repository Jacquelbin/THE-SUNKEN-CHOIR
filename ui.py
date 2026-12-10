from items import SHOP_ITEMS
from cmu_graphics import drawImage, drawRect, drawLabel
from constants import (
    MESSAGE_COLOR, MESSAGE_FADE_FRAMES, SCREEN_WIDTH,
    MASK_FULL_IMAGE, MASK_EMPTY_IMAGE, NOTE_IMAGE, NOTE_SIZE,
    HUD_LEFT, HUD_TOP, HUD_MASK_SPACING, HUD_NOTES_Y,
    PORTRAIT_IMAGE, PORTRAIT_SIZE,
    TEXT_COLOR, OVERLAY_COLOR, ACCENT_COLOR, BOSS_BAR_COLOR, BOSS_BAR_TRACK_COLOR,
    SHOP_PANEL_WIDTH, SHOP_PANEL_HEIGHT, BACKGROUND_COLOR,
    FAR_IMAGE, NEAR_IMAGE, BACKGROUND_WIDTH, FAR_FACTOR, NEAR_FACTOR,
    BOSS_TITLES,
)

def drawBackground(camera):
    """Scroll the near and far layers at different speeds."""
    layers = [(FAR_IMAGE, FAR_FACTOR), (NEAR_IMAGE, NEAR_FACTOR)]

    for path, factor in layers:
        offset = -(camera.x * factor) % BACKGROUND_WIDTH
        drawImage(path, offset - BACKGROUND_WIDTH, 0)
        drawImage(path, offset, 0)
        
def drawHud(app):
    """Draw one mask for each health slot in screen coordinates."""
    for i in range(app.player.maxMasks()):
        path = MASK_FULL_IMAGE if i < app.player.masks else MASK_EMPTY_IMAGE
        x = HUD_LEFT + i * HUD_MASK_SPACING
        drawImage(path, x, HUD_TOP)

    drawImage(NOTE_IMAGE, HUD_LEFT, HUD_NOTES_Y, align='left')
    drawLabel(str(app.notes), HUD_LEFT + NOTE_SIZE + 6, HUD_NOTES_Y,
              align='left', size=16, fill=MESSAGE_COLOR)
    drawLabel(f'Oil × {app.oil} (Q)', HUD_LEFT, HUD_NOTES_Y + 24,
              align='left', size=14, fill=MESSAGE_COLOR)
    
    if app.messageTimer > 0:
        opacity = min(100, 100 * app.messageTimer / MESSAGE_FADE_FRAMES)
        x = app.width / 2
        y = app.height - 48

        drawRect(x, y, 520, 40, align = 'center', fill = OVERLAY_COLOR,
                opacity = opacity * 0.7)
        drawLabel(app.message, x, y, size = 18, fill = MESSAGE_COLOR,
                opacity = opacity)

def drawBossBar(boss):
    """Draw the boss's remaining health in screen coordinates."""
    width = 360
    left = (SCREEN_WIDTH - width) / 2

    drawLabel(BOSS_TITLES[boss.kind], SCREEN_WIDTH / 2, 22,
              fill=TEXT_COLOR, size=16)
    drawRect(left, 38, width, 10, fill=BOSS_BAR_TRACK_COLOR)

    if boss.health > 0:
        remainingWidth = width * boss.health / boss.maxHealth
        drawRect(left, 38, remainingWidth, 10, fill=BOSS_BAR_COLOR)

def drawDialogue(app):
    dialogue = app.dialogue
    left = 40
    top = app.height - 132
    width = app.width - 2 * left
    height = 108

    drawRect(left, top, width, height, fill=OVERLAY_COLOR, opacity=90,
             border=MESSAGE_COLOR)
    drawImage(PORTRAIT_IMAGE, left + 20, top + 22,
              width=PORTRAIT_SIZE, height=PORTRAIT_SIZE)

    textX = left + 20 + PORTRAIT_SIZE + 20
    drawLabel('The Keeper', textX, top + 28,
              align='left', size=17, bold=True, fill=ACCENT_COLOR)
    drawLabel(dialogue.visibleText(), textX, top + 62,
              align='left', size=18, fill=MESSAGE_COLOR)

    if dialogue.isLineDone():
        drawLabel('▼', left + width - 24, top + height - 18,
                  size=15, fill=ACCENT_COLOR)

def drawShop(app):
    """Draw the shop over the paused room."""
    centerX = app.width / 2
    centerY = app.height / 2

    drawRect(0, 0, app.width, app.height, fill = OVERLAY_COLOR, opacity = 60)
    drawRect(centerX, centerY, SHOP_PANEL_WIDTH, SHOP_PANEL_HEIGHT,
             align='center', fill=BACKGROUND_COLOR, border=MESSAGE_COLOR)

    panelTop = centerY - SHOP_PANEL_HEIGHT / 2
    panelLeft = centerX - SHOP_PANEL_WIDTH / 2
    rowLeft = centerX
    rowWidth = SHOP_PANEL_WIDTH / 2 - 24
    rowHeight = 30     # 32 for six items; 30 fits seven (Claude)

    drawLabel("The Keeper's Shop", centerX, panelTop + 30,
              size=26, bold=True, fill=MESSAGE_COLOR)
    drawLabel('Your notes', panelLeft + 32, panelTop + 82,
              align='left', size=18, fill=MESSAGE_COLOR)
    drawImage(NOTE_IMAGE, panelLeft + 32, panelTop + 112,
              align='left', width=NOTE_SIZE, height=NOTE_SIZE)
    drawLabel(str(app.notes), panelLeft + 32 + NOTE_SIZE + 8, panelTop + 112,
              align='left', size=16, fill=MESSAGE_COLOR)
    drawLabel(f'Oil × {app.oil}', panelLeft + 32, panelTop + 148,
              align='left', size=16, fill=MESSAGE_COLOR)
    drawLabel('Your upgrades', panelLeft + 32, panelTop + 190,
              align='left', size=18, fill=MESSAGE_COLOR)

    iconX = panelLeft + 32
    for item in SHOP_ITEMS:
        if item.key in app.upgrades:
            drawImage(item.icon, iconX, panelTop + 222,
                      align='left', width=24, height=24)
            iconX += 32

    for i in range(len(SHOP_ITEMS)):
        item = SHOP_ITEMS[i]
        rowY = panelTop + 76 + i * rowHeight
        if i == app.shop.selected:
            drawRect(rowLeft, rowY - rowHeight / 2, rowWidth, rowHeight,
                     fill=MESSAGE_COLOR, opacity=22)

        drawImage(item.icon, rowLeft + 10, rowY,
                  align='left', width=24, height=24)
        drawLabel(item.name, rowLeft + 44, rowY,
                  align='left', size=16, fill=MESSAGE_COLOR)
        
        if app.shop.isSoldOut(item, app):
            drawLabel('SOLD', rowLeft + rowWidth - 12, rowY,
                    align = 'right', size = 16, fill = MESSAGE_COLOR)
        else:
            drawImage(NOTE_IMAGE, rowLeft + rowWidth - 58, rowY,
                    align='left', width=NOTE_SIZE, height=NOTE_SIZE)
            drawLabel(str(item.price), rowLeft + rowWidth - 12, rowY,
                    align='right', size=16, fill=MESSAGE_COLOR)

    selectedItem = SHOP_ITEMS[app.shop.selected]
    drawLabel(selectedItem.description, centerX, panelTop + 290,
              size=16, fill=MESSAGE_COLOR)
    
    if app.shop.message:
        drawLabel(app.shop.message, centerX, panelTop + 314,
                size = 15, fill = MESSAGE_COLOR)
    
    drawLabel('↑ / ↓: select     Enter: buy     Esc: leave',
            centerX, panelTop + 338, size=14, fill=MESSAGE_COLOR)
    
def drawControls(centerX, topY):
    """Draw the controls shared by the title and pause screens."""
    lines = [
        'Move: A / D or Left / Right',
        'Jump: Space / W / Up     Attack: J / X',
        'Dash: K / C (once learned)     Wall jump: jump on a wall',
        'Talk: S / Down     Use oil: Q     Map: M',
        'Pause: P / Esc',
    ]

    for i in range(len(lines)):
        drawLabel(lines[i], centerX, topY + i * 24, size = 16, fill = MESSAGE_COLOR)
