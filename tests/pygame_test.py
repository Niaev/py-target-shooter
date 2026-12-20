# Setting up PyGame for tests that draw or play sounds without opening a window

# General Imports
import os
import unittest
from unittest.mock import patch

# PyGame Imports
import pygame as pg
# Project Imports
from classes.art import font, lettering


class PygameTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        drivers = patch.dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
        drivers.start()
        cls.addClassCleanup(drivers.stop)
        pg.mixer.pre_init(44100, -16, 1, 512)
        pg.init()
        cls.addClassCleanup(pg.quit)
        pg.display.set_mode((600, 600))


class CanvasTest(PygameTest):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Clear cached fonts before PyGame shuts down.
        cls.addClassCleanup(font.cache_clear)
        cls.addClassCleanup(lettering.cache_clear)
