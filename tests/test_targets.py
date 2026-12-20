# Testing the size, color, and lifetime of each target

# General Imports
import unittest

# PyGame Imports
import pygame as pg

# Project Imports
from classes.targets import BigTarget, MediumTarget, SmallTarget, SuperSmallTarget


class TargetTests(unittest.TestCase):

    def test_target_sizes_colors_and_points(self):
        for kind, width, color, points, seconds, layers in (
            (BigTarget, 60, '#AD0B39', 1, 10, 5),
            (MediumTarget, 50, '#10396A', 5, 7, 5),
            (SmallTarget, 36, '#F7B226', 20, 5, 3),
            (SuperSmallTarget, 18, '#CE2791', 50, 3, 3),
        ):
            with self.subTest(target=kind.__name__):
                target = kind((120, 150))
                self.assertEqual(target.image.get_size(), (width, width))
                self.assertEqual(target.rect.size, (width, width))
                self.assertEqual(target.rect.center, (120, 150))
                self.assertEqual(target.points, points)
                self.assertEqual(target.seconds, seconds)
                self.assertEqual(target.image.get_at((0, 0)), pg.Color(color))
                self.assertEqual(target.image.get_at((width // (layers * 2), width // 2)), pg.Color('white'))
                self.assertEqual(target.image.get_at((width // 2, width // 2)), pg.Color(color))

    def test_targets_touch_without_overlapping(self):
        left = SuperSmallTarget((20, 20))
        right = SuperSmallTarget((38, 20))
        self.assertFalse(left.collide(right))
        right.rect.move_ip(-1, 0)
        self.assertTrue(left.collide(right))
