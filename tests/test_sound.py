# Checking the notes produced for the game, using the dummy mixer

# General Imports
from array import array
from unittest.mock import patch

# PyGame Imports
import pygame as pg

# Project Imports
from classes.sound import sounds, synth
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

    def test_audio_can_be_unavailable(self):
        for mixer in (None, (44100, 8, 1)):
            with self.subTest(mixer=mixer), patch('classes.sound.pg.mixer.get_init', return_value=mixer):
                self.assertEqual(sounds(), {})

    def test_named_cues_and_four_distinct_hit_sounds(self):
        cues = sounds()
        self.assertEqual(set(cues), {'tap', 'ready', 'go', 'miss', 'clear', 'over', 'badge', 1, 5, 20, 50})
        self.assertEqual(len({cues[points].get_raw() for points in (1, 5, 20, 50)}), 4)
        self.assertGreater(cues['clear'].get_length(), cues['miss'].get_length())
