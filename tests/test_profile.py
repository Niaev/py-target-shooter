# Testing what the game keeps between runs

# General Imports
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

# Project Imports
from classes.profile import Profile
from classes.round import Round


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

    def test_local_tables_and_tie_order(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'profile.json'
            profile = Profile(path)
            run = Round('endless')
            run.outcome = 'over'
            for hits, score in enumerate([30, 60, 30, 5, 12, 28, 15]):
                run.hits, run.points = hits, score
                profile.record(run)
            saved = Profile(path)
            self.assertEqual([r['hits'] for r in saved.boards['endless']], [1, 2, 0, 5, 6])
            self.assertEqual([r['hits'] for r in saved.recent], [6, 5, 4, 3, 2])
            self.assertFalse(saved.boards['normal'])
            path.write_text('{')
            broken = Profile(path)
            broken.save()
            self.assertTrue(broken.warning)
            self.assertEqual(path.read_text(), '{')

    def test_invalid_rows_and_scores_for_the_wrong_mode_are_skipped(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'profile.json'
            normal = dict(mode='normal', outcome='clear', score=50, hits=1, elapsed=60_000)
            endless = dict(normal, mode='endless', outcome='over')
            path.write_text(json.dumps({
                'normal': [None, dict(normal, hits=True), dict(normal, score=-1),
                           dict(normal, elapsed=10**12), dict(normal, outcome='paused'),
                           endless, normal],
                'endless': [normal, endless],
                'recent': [endless, normal, {}],
            }))
            profile = Profile(path)
            self.assertEqual(profile.boards, {'normal': [normal], 'endless': [endless]})
            self.assertEqual(profile.recent, [endless, normal])
            self.assertEqual(profile.best('normal'), 50)

    def test_save_error_keeps_the_profile_usable_for_this_session(self):
        with TemporaryDirectory() as directory:
            parent = Path(directory) / 'scores'
            profile = Profile(parent / 'profile.json')
            parent.write_text('existing file')
            profile.save()
            self.assertEqual(profile.warning, 'Save failed - session only')
            run = Round('normal')
            run.miss()
            profile.record(run)
            self.assertEqual(profile.recent[0]['outcome'], 'bust')
            self.assertEqual(profile.boards['normal'], [])
            self.assertEqual(parent.read_text(), 'existing file')

    def test_preferences_and_badges_from_disk(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'profile.json'
            path.write_text(json.dumps({
                'sound': False, 'effects': False, 'fullscreen': True,
                'badges': ['first', 'secret', 'unknown', 'first'],
            }))
            profile = Profile(path)
            self.assertFalse(profile.sound)
            self.assertFalse(profile.effects)
            self.assertTrue(profile.fullscreen)
            self.assertEqual(profile.badges, {'first', 'secret'})
            profile.save()
            self.assertEqual(json.loads(path.read_text())['badges'], ['first', 'secret'])
