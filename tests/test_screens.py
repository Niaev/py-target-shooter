# Testing the menus and the HUD without playing a full run

# General Imports
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

# PyGame Imports
import pygame as pg

# Project Imports
from classes.feedback import Feedback
from classes.profile import Profile
from classes.round import Round
from classes.screens import Screens, clock, title_art
from classes.targets import SuperSmallTarget
from pygame_test import CanvasTest


class ScreenTests(CanvasTest):

    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.screen = pg.Surface((600, 600))
        self.view = Screens(self.screen)
        self.game = SimpleNamespace(
            page='home', profile=Profile(Path(directory.name) / 'profile.json'),
            intro=1500, logo_hits=set(), tab='normal', toast='',
            run=Round('normal'), ready=1500, feedback=Feedback(), reason='', new_best=False,
        )

    def draw(self, page, mouse=(0, 0)):
        self.game.page = page
        self.view.draw(self.game, mouse)
        return set(self.view.actions)

    def test_title_reuses_the_pixel_logo(self):
        logo = title_art()
        self.assertEqual(logo.get_size(), (404, 222))
        self.assertEqual(logo.get_at((0, 0)).a, 0)
        self.assertTrue(pg.mask.from_surface(logo).count())
        self.assertEqual(self.draw('home'), {'quit'})
