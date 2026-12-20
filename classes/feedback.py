# Project Imports
from classes.art import DARK_RED, INK, PAPER, text
from classes.round import FIELD


class Feedback:
    """Draw floating points and misses over a shot."""

    def __init__(self):
        self.events = []

    def add(self, pos, target, effects):
        self.events.append((0, pos, target.points if target else 0))

    def advance(self, dt):
        self.events = [(age + dt, pos, points)
                       for age, pos, points in self.events if age + dt < 510]

    def draw(self, surface):
        # Keep the feedback below the HUD even when a shot is near the top.
        surface.set_clip(FIELD)
        for age, (x, y), points in self.events:
            t = age / 1000
            label = f"+{points}" if points else 'MISS!'
            cx = max(46, min(554, x))
            cy = max(FIELD.top + 16, y - 18 - int(t*72))
            text(surface, label, cx + 2, cy + 2, 40, PAPER)
            text(surface, label, cx, cy, 40, INK if points else DARK_RED)
        surface.set_clip(None)
