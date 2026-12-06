from items import SHOP_ITEMS
from constants import MAX_OIL


class Shop:
    def __init__(self):
        self.selected = 0
        self.message = ''

    def move(self, step):
        """Wrap the selection around at either end of the list."""
        self.selected = (self.selected + step) % len(SHOP_ITEMS)
        self.message = ''

    def isSoldOut(self, item, app):
        """Return True if the player already owns this upgrade."""
        return item.kind == 'upgrade' and item.key in app.upgrades

    def buy(self, app):
        """Buy the selected item; return True if the purchase went through."""
        item = SHOP_ITEMS[self.selected]

        if self.isSoldOut(item, app):
            self.message = "That one's already yours."
            return False
        
        if item.kind == 'consumable' and app.oil >= MAX_OIL:
            self.message = 'You can carry no more oil.'
            return False
        
        if app.notes < item.price:
            self.message = 'Come back with more notes.'
            return False
        
        app.notes -= item.price

        if item.kind == 'upgrade':
            app.upgrades.add(item.key)
            if item.key == 'maskShard':
                app.player.masks += 1
        else:
            app.oil += 1
        
        self.message = 'A fine choice'
        return True
