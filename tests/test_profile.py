# Testing what the game keeps between runs

# General Imports
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

# Project Imports
from classes.profile import Profile


class ProfileTests(unittest.TestCase):

    def test_directory_is_created_on_first_save(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'scores' / 'profile.json'
            profile = Profile(path)
            self.assertTrue(profile.sound and profile.effects)
            self.assertFalse(profile.fullscreen)
            profile.save()
            self.assertEqual(list(path.parent.iterdir()), [path])

    def test_options_survive_a_reload(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'profile.json'
            path.write_text('{"sound": false, "effects": false, "fullscreen": true}')
            saved = Profile(path)
            self.assertEqual((saved.sound, saved.effects, saved.fullscreen), (False, False, True))
            saved.sound = True
            saved.save()
            self.assertTrue(Profile(path).sound)

    def test_unreadable_profile_is_left_in_place(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'profile.json'
            path.write_text('{')
            saved = Profile(path)
            self.assertEqual(saved.warning, 'Save unreadable - session only')
            saved.save()
            self.assertEqual(path.read_text(), '{')
