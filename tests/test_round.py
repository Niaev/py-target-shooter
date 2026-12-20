# Testing the two game modes and what happens to targets during a run

# General Imports
from random import Random
import unittest
from unittest.mock import patch

# Project Imports
from classes.round import DURATION, FIELD, Round
from classes.targets import SuperSmallTarget


class RoundTests(unittest.TestCase):

    def test_target_draw_weights(self):
        rng = Random(10)
        with patch.object(rng, 'choices', wraps=rng.choices) as draw:
            Round('normal', rng)
        self.assertEqual(draw.call_count, 2)
        for call in draw.call_args_list:
            self.assertEqual([kind.points for kind in call.args[0]], [1, 5, 20, 50])
            self.assertEqual(call.kwargs['weights'], (4, 3, 2, 1))

    def test_unknown_mode_is_rejected(self):
        with self.assertRaises(ValueError):
            Round('hard')

    def test_smallest_target_edges_and_hud(self):
        run = Round('normal')
        run.shoot((20, FIELD.top - 1))
        self.assertEqual(run.misses, 0)
        target = SuperSmallTarget((320, 180))
        run.targets = [target]
        run.shoot(target.rect.midright)
        self.assertEqual(run.misses, 1)
        self.assertIs(run.shoot(target.rect.topleft), target)
        self.assertEqual(run.score, 50)
