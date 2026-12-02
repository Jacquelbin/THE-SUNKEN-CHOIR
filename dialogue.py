from constants import TYPE_SPEED

class Dialogue:
    def __init__(self, lines):
        self.lines = lines
        self.index = 0
        self.shown = 0

    def visibleText(self):
        return self.lines[self.index][:self.shown]

    def isLineDone(self):
        return self.shown == len(self.lines[self.index])

    def update(self):
        lineLength = len(self.lines[self.index])
        self.shown = min(self.shown + TYPE_SPEED, lineLength)

    def advance(self):
        """Return True when the player closes the last page."""
        if not self.isLineDone():
            self.shown = len(self.lines[self.index])
            return False

        if self.index == len(self.lines) - 1:
            return True

        self.index += 1
        self.shown = 0
        return False