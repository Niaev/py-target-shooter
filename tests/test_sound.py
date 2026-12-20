# Checking the notes produced for the game, using the dummy mixer

# General Imports
from array import array

# PyGame Imports
import pygame as pg

# Project Imports
from classes.sound import synth
from pygame_test import PygameTest


class SoundTests(PygameTest):

    def test_one_note_has_the_expected_sample_count_and_sign(self):
        rate, _, channels = pg.mixer.get_init()
        note = synth([(440, .05)], rate, channels)
        samples = array('h', note.get_raw())
        self.assertEqual(len(samples), 2205)
        self.assertEqual(samples[0], 0)
        self.assertGreater(max(samples), 0)
        self.assertLess(min(samples), 0)
        self.assertLess(abs(samples[-1]), 10)
