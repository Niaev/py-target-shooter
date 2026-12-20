# Testing the game using the same clicks and keys as the player

# General Imports
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

# PyGame Imports
import pygame as pg

# Project Imports
from classes.profile import Profile
from classes.round import Round
from index import Game, SIZE, logical_pos
from pygame_test import CanvasTest


class GameTests(CanvasTest):

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / 'save.json'
        self.game = Game(Profile(self.path))
        self.frame()

    def frame(self, dt=0, events=()):
        self.game.step(dt, events, pg.Rect((0, 0), SIZE))
        self.game.draw((0, 0))

    def click(self, pos, dt=0):
        if isinstance(pos, str):
            pos = self.game.view.actions[pos].center
        self.frame(dt, [pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=pos)])

    def press(self, key):
        self.frame(events=[pg.event.Event(pg.KEYDOWN, key=key)])

    def test_title_quit_is_only_triggered_by_a_left_click(self):
        quit_button = self.game.view.actions['quit']
        self.frame(events=[pg.event.Event(pg.MOUSEBUTTONDOWN, button=3, pos=quit_button.center)])
        self.assertTrue(self.game.running)
        self.click('quit')
        self.assertFalse(self.game.running)

    def test_start_opens_the_mode_picker_and_starts_either_run(self):
        for mode in ('normal', 'endless'):
            with self.subTest(mode=mode):
                self.game.show('home')
                self.frame()
                self.click('modes')
                self.assertEqual(self.game.page, 'modes')
                self.assertEqual(set(self.game.view.actions), {'back', 'badges', 'normal', 'endless'})
                self.click(mode)
                self.assertEqual(self.game.page, 'ready')
                self.frame(1500)
                self.assertEqual((self.game.page, self.game.run.mode, len(self.game.run.targets)),
                                 ('playing', mode, 2))
                self.click(self.game.run.targets[0].center)
                self.assertEqual(self.game.run.hits, 1)

    def test_crosshair_replaces_the_system_cursor_only_on_the_wall(self):
        self.game.start('normal')
        self.frame(1500)
        self.game.draw((300, 300))
        self.assertFalse(pg.mouse.get_visible())
        self.assertEqual(self.game.canvas.get_at((300, 300)), pg.Color('#182336'))
        self.game.draw((300, 20))
        self.assertTrue(pg.mouse.get_visible())

    def test_pause_button_freezes_the_run_until_resume(self):
        self.game.start('endless')
        self.frame(1500)
        self.frame(150)
        run = self.game.run
        left = [target.remaining for target in run.targets]
        self.click('pause')
        self.assertEqual(self.game.page, 'paused')
        self.frame(1000)
        self.assertEqual((run.elapsed, [target.remaining for target in run.targets]), (150, left))
        self.click('resume')
        self.assertEqual(self.game.page, 'ready')

    def test_paused_round_can_be_restarted_or_abandoned(self):
        self.game.start('normal')
        self.frame(1500)
        self.frame(150)
        old = self.game.run
        self.click('pause')
        self.click('retry')
        self.assertIsNot(self.game.run, old)
        self.assertEqual(self.game.run.elapsed, 0)
        self.frame(1500)
        self.click('pause')
        self.click('home')
        self.assertEqual(self.game.page, 'home')
        self.assertEqual(Profile(self.path).recent, [])

    def test_focus_loss_pauses_play(self):
        self.game.start('endless')
        self.frame(1500)
        self.frame(150, [pg.event.Event(pg.WINDOWFOCUSLOST)])
        self.assertEqual(self.game.page, 'paused')
        self.frame(1000)
        self.assertEqual(self.game.run.elapsed, 150)

    def test_last_countdown_click_cannot_spoil_a_new_run(self):
        self.click('modes')
        self.click('normal')
        self.click((5, 100), 1500)
        self.assertEqual(self.game.page, 'playing')
        self.assertEqual(self.game.run.misses, 0)

    def test_escape_pauses_a_countdown_and_resumes_with_a_fresh_one(self):
        self.click('modes')
        self.click('normal')
        self.frame(600)
        self.press(pg.K_ESCAPE)
        self.assertEqual(self.game.page, 'paused')
        self.frame(8000)
        self.press(pg.K_ESCAPE)
        self.assertEqual((self.game.page, self.game.ready), ('ready', 1500))
        self.frame(1500)
        self.assertEqual((self.game.page, self.game.run.elapsed), ('playing', 0))

    def test_expiration_finishes_before_a_queued_click(self):
        self.click('modes')
        self.click('normal')
        self.frame(1500)
        target = self.game.run.targets[0]
        target.remaining = 100
        self.click(target.center, dt=100)
        self.assertEqual((self.game.page, self.game.run.hits, self.game.run.elapsed), ('results', 0, 100))
        self.assertEqual(self.game.reason, 'Target expired')

    def test_two_queued_clicks_do_not_hit_a_replacement_target(self):
        self.click('modes')
        self.click('endless')
        self.frame(1500)
        pos = self.game.run.targets[0].center
        events = [pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=pos) for _ in range(2)]
        self.frame(events=events)
        self.assertEqual((self.game.run.hits, self.game.run.misses, len(self.game.run.targets)), (1, 1, 2))

    def test_menu_to_perfect_minute_and_bust(self):
        self.click('modes')
        self.click('normal')
        self.frame(1500)
        run = self.game.run
        for _ in range(119):
            self.click(run.targets[0].center, 500)
        self.frame(500)
        self.assertEqual(self.game.page, 'results')
        self.assertEqual(run.outcome, 'clear')
        self.assertEqual(run.hits, 119)
        self.assertEqual(Profile(self.path).best('normal'), run.score)
        self.click('retry')
        self.frame(1500)
        self.click(self.game.run.targets[0].center)
        self.click((1, 90))
        self.assertEqual(self.game.page, 'results')
        self.assertEqual(self.game.run.score, 0)
        saved = Profile(self.path)
        self.assertEqual(saved.recent[0]['outcome'], 'bust')
        self.assertEqual(len(saved.boards['normal']), 1)

    def test_records_tabs_show_rankings_and_recent_runs(self):
        run = Round('endless')
        run.hits, run.points, run.elapsed, run.outcome = 3, 90, 12_000, 'over'
        self.game.profile.record(run)
        self.click('records')
        self.assertEqual(self.game.page, 'records')
        self.click('tab_endless')
        self.assertEqual(self.game.tab, 'endless')
        with patch('classes.screens.text') as draw_text:
            self.game.draw((0, 0))
        self.assertIn(90, [call.args[1] for call in draw_text.call_args_list])
        self.click('tab_recent')
        self.assertEqual(self.game.tab, 'recent')
        self.click('back')
        self.assertEqual(self.game.page, 'home')

    def test_global_sound_key_saves_the_preference(self):
        self.assertTrue(self.game.profile.sound)
        self.press(pg.K_m)
        self.assertFalse(Profile(self.path).sound)
        self.press(pg.K_m)
        self.assertTrue(Profile(self.path).sound)

    def test_options_screen_saves_sound_and_effects(self):
        self.click('options')
        self.assertEqual(self.game.page, 'options')
        self.click('sound')
        self.click('effects')
        saved = Profile(self.path)
        self.assertFalse(saved.sound)
        self.assertFalse(saved.effects)
        self.click('back')
        self.assertEqual(self.game.page, 'home')

    def test_scaled_clicks(self):
        viewport = pg.Rect(420, 0, 1080, 1080)
        self.assertEqual(logical_pos((960, 540), viewport), (300, 300))
        self.assertEqual(logical_pos((1499, 1079), viewport), (599, 599))
        self.frame(events=[pg.event.Event(pg.MOUSEBUTTONDOWN, button=3, pos=(300, 305))])
        self.assertEqual(self.game.page, 'home')

    def test_fullscreen_preference_and_return_to_window(self):
        self.click('options')
        self.click('fullscreen')
        self.assertTrue(Profile(self.path).fullscreen)
        self.frame(events=[pg.event.Event(pg.KEYDOWN, key=pg.K_F11)])
        self.assertFalse(Profile(self.path).fullscreen)
        self.assertEqual(pg.display.get_surface().get_size(), SIZE)

    def test_letterbox_click_does_not_reach_the_game(self):
        viewport = pg.Rect(420, 0, 1080, 1080)
        self.game.step(0, [pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=(419, 560))], viewport)
        self.assertEqual(self.game.page, 'home')
        self.game.step(0, [pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=(960, 560))], viewport)
        self.assertEqual(self.game.page, 'modes')

    def test_credits_and_escape_to_quit(self):
        self.click('credits')
        self.assertEqual(self.game.page, 'credits')
        self.click('back')
        self.press(pg.K_ESCAPE)
        self.assertFalse(self.game.running)

    def test_target_and_miss_play_their_own_cues(self):
        self.game.start('endless')
        self.frame(1500)
        target = self.game.run.targets[0]
        with patch.object(self.game, 'play') as play:
            self.click(target.center)
            self.assertEqual([call.args[0] for call in play.call_args_list], [target.points, 'badge'])
        with patch.object(self.game, 'play') as play:
            self.click((0, 90))
            play.assert_called_once_with('miss')

    def test_shots_feed_the_playfield_popups(self):
        self.game.start('endless')
        self.frame(1500)
        target = self.game.run.targets[0]
        self.click(target.center)
        self.click((0, 90))
        self.assertEqual([event[2] for event in self.game.feedback.events], [target.points, 0])
        self.frame(510)
        self.assertEqual(self.game.feedback.events, [])

    def test_title_animation_keeps_start_clickable(self):
        self.frame(420)
        self.assertEqual(self.game.canvas.get_at((304, 230)), pg.Color('#182336'))
        self.click('modes')
        self.assertEqual(self.game.page, 'modes')

    def test_title_target_resets_after_four_seconds(self):
        self.click('logo0')
        self.assertNotIn('logo0', self.game.view.actions)
        self.frame(3999)
        self.assertNotIn('logo0', self.game.view.actions)
        self.frame(1)
        self.assertIn('logo0', self.game.view.actions)

    def test_restart_from_pause_leaves_no_score(self):
        self.click('modes')
        self.click('endless')
        self.frame(1500)
        self.click(self.game.run.targets[0].center)
        self.click('pause')
        self.click('retry')
        self.assertEqual((self.game.page, self.game.run.mode, self.game.run.hits), ('ready', 'endless', 0))
        saved = Profile(self.path)
        self.assertEqual(saved.recent, [])
        self.assertEqual(saved.badges, {'first'})

    def test_first_hit_persists_the_badge_and_shows_a_timed_toast(self):
        self.game.start('normal')
        self.frame(1500)
        self.click(self.game.run.targets[0].center)
        self.assertEqual(Profile(self.path).badges, {'first'})
        self.assertEqual(self.game.toast, 'First pop')
        self.frame(2300)
        self.assertEqual(self.game.toast, '')

    def test_badges_go_back_to_their_parent_menu(self):
        self.click('modes')
        self.click('badges')
        self.press(pg.K_ESCAPE)
        self.assertEqual(self.game.page, 'modes')
        self.click('back')
        self.click('records')
        self.click('tab_recent')
        self.click('badges')
        self.click('back')
        self.assertEqual((self.game.page, self.game.tab), ('records', 'recent'))

    def test_secret_needs_both_title_targets_before_they_reset(self):
        self.click('logo0')
        self.frame(4000)
        self.assertEqual(self.game.logo_hits, set())
        self.click('logo1')
        self.assertNotIn('secret', self.game.profile.badges)
        self.click('logo0')
        self.assertEqual(Profile(self.path).badges, {'secret'})
        self.frame(900)
        self.assertEqual(self.game.logo_hits, set())

    def test_title_secret_options_and_endless(self):
        self.click('logo1')
        self.click('logo0')
        self.click('options')
        self.click('sound')
        self.click('effects')
        self.click('back')
        self.click('modes')
        self.click('endless')
        self.frame(1500)
        self.click(self.game.run.targets[0].center)
        for _ in range(3):
            self.click((0, 100))
        self.assertEqual(self.game.page, 'results')
        self.click('home')
        self.click('records')
        self.click('tab_endless')
        self.click('badges')
        saved = Profile(self.path)
        self.assertFalse(saved.effects or saved.sound)
        self.assertEqual(saved.badges, {'secret', 'first'})
        self.assertGreater(saved.best('endless'), 0)
