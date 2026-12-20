# Checking the generated artwork at a few known pixels

# PyGame Imports
import pygame as pg

# Project Imports
from classes.art import text
from pygame_test import CanvasTest


class ArtTests(CanvasTest):

    def test_text_can_be_fitted_and_right_aligned(self):
        surface = pg.Surface((100, 100))
        text(surface, '1234567890', 80, 50, 40, 'white', 'right', 20)
        bounds = pg.mask.from_threshold(surface, 'white', (1, 1, 1, 255)).get_bounding_rects()
        self.assertTrue(bounds)
        self.assertTrue(all(60 <= rect.left < rect.right <= 80 for rect in bounds))
