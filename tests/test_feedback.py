# Testing the floating score and miss effects

# General Imports
from unittest.mock import patch

# PyGame Imports
import pygame as pg

# Project Imports
from classes.feedback import Feedback
from classes.round import FIELD
from classes.targets import SmallTarget
from pygame_test import CanvasTest


class FeedbackTests(CanvasTest):

    def test_effects_off_leaves_the_hit_and_miss_labels(self):
        feedback = Feedback()
        feedback.add((0, FIELD.top), SmallTarget((0, FIELD.top)), effects=False)
        feedback.add((590, 320), None, effects=False)
        self.assertEqual([event[3] for event in feedback.events], [[], []])
        screen = pg.Surface((600, 600))
        with patch('classes.feedback.text') as draw_text:
            feedback.draw(screen)
        self.assertEqual([call.args[1:4] for call in draw_text.call_args_list],
                         [('+20', 48, 98), ('+20', 46, 96), ('MISS!', 556, 304), ('MISS!', 554, 302)])

    def test_labels_expire_after_510_milliseconds(self):
        feedback = Feedback()
        feedback.add((200, 150), None, effects=False)
        feedback.advance(509)
        self.assertEqual(feedback.events[0][0], 509)
        feedback.advance(1)
        self.assertEqual(feedback.events, [])

    def test_hit_creates_twelve_fragments(self):
        target = SmallTarget((250, 330))
        feedback = Feedback()
        feedback.add(target.center, target, effects=True)
        age, pos, points, fragments = feedback.events[0]
        self.assertEqual((age, pos, points), (0, (250, 330), 20))
        self.assertEqual(len(fragments), 12)
        for vx, vy, color in fragments:
            self.assertTrue(-145 <= vx <= 145)
            self.assertTrue(-205 <= vy <= 60)
            self.assertIn(color, ('#F7B226', '#f9f6e7', '#182336'))

    def test_particles_are_clipped_out_of_the_hud(self):
        feedback = Feedback()
        feedback.events = [(100, (200, FIELD.top), 0, [(0, -120, 'white')])]
        screen = pg.Surface((600, 600))
        feedback.draw(screen)
        self.assertEqual(screen.get_at((200, 74)), pg.Color('black'))
        self.assertEqual(screen.get_clip(), screen.get_rect())
