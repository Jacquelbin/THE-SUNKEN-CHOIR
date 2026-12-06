class Item:
    def __init__(self, key, name, price, description, icon, kind):
        self.key = key
        self.name = name
        self.price = price
        self.description = description
        self.icon = icon
        self.kind = kind


SHOP_ITEMS = [
    Item('lanternOil', 'Lantern Oil', 10, 'Use it to restore two masks.',
         'images/items/lantern_oil.png', 'consumable'),
    Item('echoCharm', 'Echo Charm', 20, 'Collect more notes from each drop.',
         'images/items/echo_charm.png', 'upgrade'),
    Item('quickWrist', 'Quick Wrist', 25, 'Swing again sooner.',
         'images/items/quick_wrist.png', 'upgrade'),
    Item('swiftFeather', 'Swift Feather', 25, 'Dash again in half the time.',
         'images/items/swift_feather.png', 'upgrade'),
    Item('longNail', 'Long Nail', 30, 'Extend the reach of your slash.',
         'images/items/long_nail.png', 'upgrade'),
    Item('maskShard', 'Mask Shard', 35, 'Gain one extra mask of health.',
         'images/items/mask_shard.png', 'upgrade'),
    Item('heavyNail', 'Heavy Nail', 40, 'Deal one more damage per hit.',
         'images/items/heavy_nail.png', 'upgrade'),
]
