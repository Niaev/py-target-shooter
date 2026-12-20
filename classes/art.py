# General Imports
from functools import lru_cache
from pathlib import Path
from random import Random

# PyGame Imports
import pygame as pg

ROOT = Path(__file__).resolve().parents[1]
INK = '#182336'
SLATE = '#33435a'
MUTED = '#4b5b69'
PAPER = '#f9f6e7'
RED = '#e33943'
DARK_RED = '#a32237'
YELLOW = '#ffca48'
BLUE = '#2368a5'


@lru_cache
def font(size):
    return pg.font.Font(ROOT / 'data/fonts/console/pixeldroidConsoleRegular.ttf', size)


@lru_cache(maxsize=256)
def lettering(value, size, color):
    surface = font(size).render(value, False, color)
    # Trim the empty space so the letters line up with the controls.
    return surface.subsurface(surface.get_bounding_rect())


def text(surface, value, x, y, size=32, color=INK, align='centerx', width=None):
    image = lettering(str(value), size, color)
    if width and image.get_width() > width:
        image = pg.transform.scale_by(image, width / image.get_width())
    rect = image.get_rect(centery=y)
    setattr(rect, align, x)
    surface.blit(image, rect)


def box(surface, color, x, y, w, h):
    pg.draw.rect(surface, color, (x, y, w, h))

def bolt(surface, x, y):
    box(surface, '#eef0e5', x - 5, y - 3, 10, 10)
    box(surface, '#98a29f', x - 5, y - 5, 10, 10)
    box(surface, '#7e898b', x - 3, y - 1, 6, 2)

def wall():
    # Use the same concrete pattern each time the game starts.
    rng = Random(90)
    surface = pg.Surface((600, 600))
    for y in range(0, 600, 200):
        for x in range(-150 if y == 200 else 0, 600, 300):
            box(surface, rng.choice(('#ced2cd', '#cbd0cb', '#c9cfcb')), x, y, 300, 200)
            box(surface, '#aeb7b5', x, y, 300, 2)
            box(surface, '#e5e8dd', x, y + 2, 300, 2)
            box(surface, '#aeb7b5', x, y, 2, 200)
            box(surface, '#e5e8dd', x + 2, y + 3, 2, 197)
            for dx in (20, 282):
                for dy in (20, 182):
                    bolt(surface, x + dx, y + dy)
    for _ in range(2400):
        x, y = rng.randrange(300) * 2, rng.randrange(300) * 2
        color = rng.choice(('#bbc3bf', '#dce0d7', '#c0c8c3'))
        box(surface, color, x, y, rng.choice((2, 2, 4, 6)), 2)
    for _ in range(54):
        x, y = rng.randrange(150) * 4, rng.randrange(150) * 4
        box(surface, '#e4e6dc', x, y + 2, 8, 4)
        box(surface, '#abb5b2', x, y, 8, 4)
        box(surface, '#abb5b2', x - 4, y + 2, 4, 2)
    return surface
