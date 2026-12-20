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


def stripes(surface, x, y, count, color):
    for i in range(count):
        for row in range(4):
            box(surface, color, x + i * 16 - row * 2, y + row * 3, 9, 3)


ICONS = {
    'play': ('1100000', '1111000', '1111110', '1111111', '1111110', '1111000', '1100000'),
    'cup': ('0111110', '1111111', '1011101', '0111110', '0001000', '0011100', '0111110'),
    'back': ('0001000', '0011000', '0110000', '1111111', '0110000', '0011000', '0001000'),
    'pause': ('11011',) * 6,
    'star': ('0001000', '0011100', '1111111', '0111110', '0011100', '0110110', '0100010'),
    'lock': ('0011100', '0100010', '0100010', '1111111', '1110111', '1110111', '1111111'),
    'sound': ('0001000', '0011001', '1111010', '1111010', '1111010', '0011001', '0001000'),
    'silent': ('0001000', '0011000', '1111010', '1111001', '1111010', '0011000', '0001000'),
    'clock': ('0011100', '0100010', '1001001', '1001101', '1000001', '0100010', '0011100'),
    'infinity': ('000000000', '011000110', '100101001', '100010001', '100101001', '011000110', '000000000'),
}


def icon(surface, name, x, y, color=PAPER, scale=3):
    rows = ICONS[name]
    x -= len(rows[0]) * scale // 2
    y -= len(rows) * scale // 2
    for j, row in enumerate(rows):
        for i, bit in enumerate(row):
            if bit == '1':
                box(surface, color, x + i * scale, y + j * scale, scale, scale)


def panel(surface, rect, color=PAPER):
    pg.draw.rect(surface, '#879293', rect.move(4, 6))
    pg.draw.rect(surface, INK, rect)
    pg.draw.rect(surface, color, rect.inflate(-8, -8))


def button(surface, rect, label, hover=False, primary=False, symbol=None, size=40):
    x, y, w, h = rect
    if hover:
        y -= 2
    face = (('#fe5151' if hover else RED) if primary else
            ('#485c78' if hover else SLATE))
    box(surface, '#879293', x + 4, rect.y + 6, w, h)
    box(surface, INK, x, y, w, rect.bottom + 3 - y)
    box(surface, DARK_RED if primary else '#243145', x + 4, y + 4, w - 8, h - 6)
    box(surface, face, x + 4, y + 4, w - 8, h - 11)
    box(surface, '#ff7972' if primary else '#667991', x + 4, y + 4, w - 8, 3)
    cy = y + h // 2 - 1
    if symbol:
        icon(surface, symbol, x + 30, cy, YELLOW if symbol == 'cup' else PAPER)
    if label:
        text(surface, label, rect.centerx + (9 if symbol else 0), cy,
             size, PAPER, width=w - (78 if symbol else 20))


def crosshair(surface, pos):
    x, y = pos
    for color, extra in ((PAPER, 2), (INK, 0)):
        for direction in (-1, 1):
            offset = 7 if direction > 0 else -19
            box(surface, color, x + offset - extra, y - 2 - extra, 12 + extra*2, 4 + extra*2)
            box(surface, color, x - 2 - extra, y + offset - extra, 4 + extra*2, 12 + extra*2)
    box(surface, INK, x - 1, y - 1, 3, 3)
