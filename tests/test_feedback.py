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
