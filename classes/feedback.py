# General Imports
import random

# Project Imports
from classes.art import DARK_RED, INK, PAPER, RED, box, text
from classes.round import FIELD


class Feedback:
    """Draw floating points, misses, and the pixels from a hit."""

    def __init__(self):
        self.events = []

    def add(self, pos, target, effects):
        fragments = []
        if effects:
            for _ in range(12):
                fragments.append((random.randint(-145, 145), random.randint(-205, 60),
                                  random.choice((target.color if target else RED, PAPER, INK))))
        self.events.append((0, pos, target.points if target else 0, fragments))

    def advance(self, dt):
        self.events = [(age + dt, pos, points, parts)
                       for age, pos, points, parts in self.events if age + dt < 510]

    def draw(self, surface):
        # Keep the feedback below the HUD even when a shot is near the top.
        surface.set_clip(FIELD)
        for age, (x, y), points, parts in self.events:
            t = age / 1000
            for vx, vy, color in parts:
                size = max(1, 6 - age // 90)
                box(surface, color, x + vx*t, y + vy*t + 310*t*t, size, size)
            label = f"+{points}" if points else 'MISS!'
            cx = max(46, min(554, x))
            cy = max(FIELD.top + 16, y - 18 - int(t*72))
            text(surface, label, cx + 2, cy + 2, 40, PAPER)
            text(surface, label, cx, cy, 40, INK if points else DARK_RED)
        surface.set_clip(None)
