# Checking the generated artwork at a few known pixels

# PyGame Imports
import pygame as pg

# Project Imports
from classes.art import button, crosshair, icon, text, wall
from pygame_test import CanvasTest


class ArtTests(CanvasTest):

    def test_text_can_be_fitted_and_right_aligned(self):
        surface = pg.Surface((100, 100))
        text(surface, '1234567890', 80, 50, 40, 'white', 'right', 20)
        bounds = pg.mask.from_threshold(surface, 'white', (1, 1, 1, 255)).get_bounding_rects()
        self.assertTrue(bounds)
        self.assertTrue(all(60 <= rect.left < rect.right <= 80 for rect in bounds))

    def test_wall_draws_a_seam_and_bolt(self):
        surface = wall()
        self.assertEqual(surface.get_size(), (600, 600))
        self.assertEqual(surface.get_at((0, 0)), pg.Color('#aeb7b5'))
        self.assertEqual(surface.get_at((20, 20)), pg.Color('#7e898b'))
        self.assertEqual(surface.get_at((150, 250)), pg.Color('#aeb7b5'))
        self.assertEqual(pg.image.tobytes(surface, 'RGB'), pg.image.tobytes(wall(), 'RGB'))

    def test_pause_icon_has_a_gap(self):
        surface = pg.Surface((100, 100))
        icon(surface, 'pause', 10, 10, 'white', 2)
        self.assertEqual(surface.get_at((5, 4)), pg.Color('white'))
        self.assertEqual(surface.get_at((9, 4)), pg.Color('black'))
        self.assertEqual(surface.get_at((13, 4)), pg.Color('white'))

    def test_hover_raises_and_brightens_a_button(self):
        surface = pg.Surface((100, 100))
        rect = pg.Rect(10, 10, 50, 24)
        button(surface, rect, '', primary=True)
        self.assertEqual(surface.get_at((10, 8)), pg.Color('black'))
        self.assertEqual(surface.get_at((15, 18)), pg.Color('#e33943'))
        button(surface, rect, '', hover=True, primary=True)
        self.assertEqual(surface.get_at((10, 8)), pg.Color('#182336'))
        self.assertEqual(surface.get_at((15, 18)), pg.Color('#fe5151'))

    def test_crosshair_outline_and_center(self):
        surface = pg.Surface((100, 100))
        crosshair(surface, (50, 50))
        self.assertEqual(surface.get_at((32, 50)), pg.Color('#182336'))
        self.assertEqual(surface.get_at((55, 50)), pg.Color('#f9f6e7'))
        self.assertEqual(surface.get_at((50, 50)), pg.Color('#182336'))
        self.assertEqual(surface.get_at((50, 54)), pg.Color('black'))
