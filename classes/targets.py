# General Imports
from time import monotonic

# PyGame Imports
import pygame as pg


class Target(pg.sprite.Sprite):
    """Square target that can be drawn as a PyGame sprite."""

    def __init__(self, center, layers, size, colors, seconds):
        super().__init__()
        self.center = center
        self.size = size
        self.color = colors[0]
        self.image = pg.Surface(size)
        self.rect = self.image.get_rect(center=center)
        # Draw the rings on one surface so the outer square is the hitbox.
        for i in range(layers):
            inset = i * size[0] // layers
            pg.draw.rect(self.image, colors[i % 2], self.image.get_rect().inflate(-inset, -inset))

        self.seconds = seconds
        self.start = monotonic()
        self.lifetime = seconds * 1000
        self.remaining = self.lifetime

    def time_over(self):
        """Check if the target time is over in the standalone tests."""
        return monotonic() - self.start >= self.seconds

    def collide(self, obj):
        return self.rect.colliderect(obj.rect)


class BigTarget(Target):
    points = 1

    def __init__(self, center):
        super().__init__(center, 5, (60, 60), ('#AD0B39', 'white'), 10)


class MediumTarget(Target):
    points = 5

    def __init__(self, center):
        super().__init__(center, 5, (50, 50), ('#10396A', 'white'), 7)


class SmallTarget(Target):
    points = 20

    def __init__(self, center):
        super().__init__(center, 3, (36, 36), ('#F7B226', 'white'), 5)


class SuperSmallTarget(Target):
    points = 50

    def __init__(self, center):
        super().__init__(center, 3, (18, 18), ('#CE2791', 'white'), 3)


TYPES = (BigTarget, MediumTarget, SmallTarget, SuperSmallTarget)
