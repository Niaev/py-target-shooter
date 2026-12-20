# General Imports
import math

# PyGame Imports
import pygame as pg

# Project Imports
from classes.art import (
    BLUE, DARK_RED, INK, MUTED, PAPER, RED, SLATE, YELLOW,
    box, button, crosshair, icon, panel, stripes, text, wall,
)
from classes.logo import Logo
from classes.round import BADGES, DURATION, FIELD
from classes.targets import TYPES


def clock(ms):
    minutes, seconds = divmod(ms // 1000, 60)
    return f"{minutes:02}:{seconds:02}"


def title_art():
    art = pg.transform.scale(Logo(0).image, (400, 216))
    with pg.PixelArray(art) as pixels:
        pixels.replace(pg.Color('black'), pg.Color(INK))
    shadow = pg.mask.from_surface(art).to_surface(setcolor='#97a2a2', unsetcolor=None)
    image = pg.Surface((404, 222), pg.SRCALPHA)
    image.blit(shadow, (4, 6))
    image.blit(art, (0, 0))
    return image


class Screens:
    """Draw the current screen and keep the rectangles for its controls."""

    def __init__(self, surface):
        self.canvas = surface
        self.wall = wall()
        self.logo = title_art()
        self.actions = {}

    def draw(self, game, mouse):
        # Only the controls drawn on this screen should accept clicks.
        self.actions.clear()
        self.mouse = mouse
        self.profile = game.profile
        s = self.canvas
        s.blit(self.wall, (0, 0))
        getattr(self, game.page)(game)


    def control(self, action, label, rect, primary=False, symbol=None, size=40):
        rect = pg.Rect(rect)
        self.actions[action] = rect
        button(self.canvas, rect, label, rect.collidepoint(self.mouse), primary, symbol, size)

    def home(self, game):
        s = self.canvas
        s.blit(self.logo, (100, 34))
        for i, color in enumerate((RED, BLUE)):
            rect = pg.Rect(284 + i * 48, 210, 40, 40)
            pg.draw.rect(s, '#97a2a2', rect.move(4, 6))
            pg.draw.rect(s, color, rect)
            pg.draw.rect(s, PAPER, rect.inflate(-16, -16))
            pg.draw.rect(s, color, rect.inflate(-32, -32))
        for x, y, w in ((383, 104, 80), (383, 120, 116), (383, 136, 56)):
            box(s, RED, x, y, w, 8)
        box(s, RED, 132, 66, 8, 8)
        box(s, INK, 0, 550, 600, 50)
        self.actions['quit'] = pg.Rect(456, 550, 144, 50)
        for action, label, x in (('quit', 'QUIT', 544),):
            color = YELLOW if self.actions[action].collidepoint(self.mouse) else PAPER
            text(s, label, x, 575, 32, color)
        stripes(s, 227, 569, 10, SLATE)
