# Testing the menus and the HUD without playing a full run

# General Imports
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

# PyGame Imports
import pygame as pg

# Project Imports
from classes.feedback import Feedback
from classes.profile import Profile
from classes.round import Round
from classes.screens import Screens, clock, title_art
from classes.targets import SuperSmallTarget
from pygame_test import CanvasTest


class ScreenTests(CanvasTest):

    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.screen = pg.Surface((600, 600))
        self.view = Screens(self.screen)
        self.game = SimpleNamespace(
            page='home', profile=Profile(Path(directory.name) / 'profile.json'),
            intro=1500, logo_hits=set(), tab='normal', toast='',
            run=Round('normal'), ready=1500, feedback=Feedback(), reason='', new_best=False,
        )

    def draw(self, page, mouse=(0, 0)):
        self.game.page = page
        self.view.draw(self.game, mouse)
        return set(self.view.actions)

    def test_title_reuses_the_pixel_logo(self):
        logo = title_art()
        self.assertEqual(logo.get_size(), (404, 222))
        self.assertEqual(logo.get_at((0, 0)).a, 0)
        self.assertTrue(pg.mask.from_surface(logo).count())
        self.assertIn('quit', self.draw('home'))

    def test_clock_formats_whole_seconds(self):
        self.assertEqual(clock(999), '00:00')
        self.assertEqual(clock(61_999), '01:01')
        self.assertEqual(clock(600_000), '10:00')

    def test_hud_reports_each_modes_clock_score_and_misses(self):
        self.game.run.mode = 'normal'
        self.game.run.elapsed = 59_001
        self.game.run.points = 20
        self.game.run.misses = 1
        with patch('classes.screens.text') as draw_text:
            self.draw('playing')
        values = [call.args[1] for call in draw_text.call_args_list]
        self.assertEqual(values, ['TIME', 'MISSES', 'SCORE', '00:01', 20])
        self.assertEqual(self.screen.get_at((423, 40)), pg.Color('#e33943'))
        self.game.run.mode = 'endless'
        self.game.run.limit = 3
        with patch('classes.screens.text') as draw_text:
            self.draw('playing')
        values = [call.args[1] for call in draw_text.call_args_list]
        self.assertIn('00:59', values)
        self.assertEqual(self.screen.get_at((391, 40)), pg.Color('#e33943'))
        self.assertEqual(self.screen.get_at((455, 40)), pg.Color('#a8b5c5'))

    def test_normal_hud_bar_shrinks_with_the_remaining_time(self):
        self.game.run.elapsed = 30_000
        self.draw('playing')
        self.assertEqual(self.screen.get_at((299, 77)), pg.Color('#e33943'))
        self.assertEqual(self.screen.get_at((300, 77)), pg.Color('#182336'))
        self.game.run.mode = 'endless'
        self.draw('playing')
        self.assertEqual(self.screen.get_at((0, 77)), pg.Color('#182336'))

    def test_targets_cast_a_shadow_on_the_wall(self):
        target = SuperSmallTarget((200, 200))
        self.game.run.targets = [target]
        self.draw('playing')
        self.assertEqual(self.screen.get_at((200, 200)), pg.Color('#CE2791'))
        self.assertEqual(self.screen.get_at((208, 200)), pg.Color('#182336'))
        self.assertEqual(self.screen.get_at((210, 210)), pg.Color('#899496'))

    def test_target_time_bar_shrinks_and_turns_red(self):
        target = SuperSmallTarget((200, 200))
        self.game.run.targets = [target]
        target.remaining = 1500
        self.draw('playing')
        self.assertEqual(self.screen.get_at((183, 218)), pg.Color('#182336'))
        self.assertEqual(self.screen.get_at((210, 218)), pg.Color('#919c9c'))
        target.remaining = 500
        self.draw('playing')
        self.assertEqual(self.screen.get_at((183, 218)), pg.Color('#e33943'))
        self.assertEqual(self.screen.get_at((190, 218)), pg.Color('#919c9c'))

    def test_target_entrance_outline_shrinks_then_disappears(self):
        target = SuperSmallTarget((200, 200))
        self.game.run.targets = [target]
        self.draw('playing')
        self.assertEqual(self.screen.get_at((174, 200)), pg.Color('#f9f6e7'))
        target.remaining -= 100
        self.draw('playing')
        self.assertEqual(self.screen.get_at((183, 200)), pg.Color('#f9f6e7'))
        self.assertNotEqual(self.screen.get_at((174, 200)), pg.Color('#f9f6e7'))
        target.remaining -= 50
        self.draw('playing')
        self.assertNotEqual(self.screen.get_at((183, 200)), pg.Color('#f9f6e7'))

    def test_expiring_target_flashes_or_stays_red_with_effects_off(self):
        target = SuperSmallTarget((200, 200))
        self.game.run.targets = [target]
        target.remaining = 650
        self.draw('playing')
        self.assertEqual(self.screen.get_at((186, 200)), pg.Color('#e33943'))
        target.remaining = 800
        self.draw('playing')
        self.assertNotEqual(self.screen.get_at((186, 200)), pg.Color('#e33943'))
        self.game.profile.effects = False
        self.draw('playing')
        self.assertEqual(self.screen.get_at((186, 200)), pg.Color('#e33943'))

    def test_results_offer_retry_in_both_modes(self):
        for mode, outcome in (('normal', 'clear'), ('normal', 'bust'), ('endless', 'over')):
            with self.subTest(mode=mode, outcome=outcome):
                self.game.run.mode = mode
                self.game.run.outcome = outcome
                self.assertEqual(self.draw('results'), {'back', 'retry', 'modes', 'home'})

    def test_title_draws_a_logo_and_hides_a_shot_target(self):
        logo = title_art()
        self.assertEqual(logo.get_size(), (404, 222))
        self.assertEqual(logo.get_at((0, 0)).a, 0)
        self.assertTrue(pg.mask.from_surface(logo).count())
        self.draw('home', (303, 232))
        pos = self.view.actions['logo0'].center
        self.assertEqual(self.screen.get_at(pos), pg.Color('#e33943'))
        self.game.logo_hits.add(0)
        actions = self.draw('home')
        self.assertNotIn('logo0', actions)
        self.assertIn('logo1', actions)
        self.assertNotEqual(self.screen.get_at(pos), pg.Color('#e33943'))

    def test_only_the_visible_controls_are_clickable(self):
        for page, actions in (
            ('home', {'logo0', 'logo1', 'modes', 'records', 'options', 'credits', 'sound', 'quit'}),
            ('modes', {'back', 'badges', 'normal', 'endless'}),
            ('options', {'back', 'sound', 'effects', 'fullscreen'}),
            ('credits', {'back'}),
            ('records', {'back', 'tab_normal', 'tab_endless', 'tab_recent', 'badges'}),
            ('badges', {'back'}),
            ('ready', {'pause'}),
            ('playing', {'pause'}),
            ('paused', {'pause', 'resume', 'retry', 'home'}),
        ):
            with self.subTest(page=page):
                self.assertEqual(self.draw(page), actions)

    def test_profile_errors_are_visible_on_the_title_screen(self):
        self.game.profile.warning = 'Save unreadable - session only'
        self.draw('home')
        self.assertEqual(self.screen.get_at((0, 526)), pg.Color('#a32237'))
