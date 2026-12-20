# Testing the game using the same clicks and keys as the player

# General Imports
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

# PyGame Imports
import pygame as pg

# Project Imports
from classes.profile import Profile
from index import Game, SIZE
from pygame_test import CanvasTest


class GameTests(CanvasTest):

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / 'save.json'
        self.game = Game(Profile(self.path))
        self.frame()

    def frame(self, dt=0, events=()):
        self.game.step(dt, events, pg.Rect((0, 0), SIZE))
        self.game.draw((0, 0))

    def click(self, pos, dt=0):
        if isinstance(pos, str):
            pos = self.game.view.actions[pos].center
        self.frame(dt, [pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=pos)])

    def press(self, key):
        self.frame(events=[pg.event.Event(pg.KEYDOWN, key=key)])

    def test_title_quit_is_only_triggered_by_a_left_click(self):
        quit_button = self.game.view.actions['quit']
        self.frame(events=[pg.event.Event(pg.MOUSEBUTTONDOWN, button=3, pos=quit_button.center)])
        self.assertTrue(self.game.running)
        self.click('quit')
        self.assertFalse(self.game.running)
