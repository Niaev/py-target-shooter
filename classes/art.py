# General Imports
from functools import lru_cache
from pathlib import Path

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
