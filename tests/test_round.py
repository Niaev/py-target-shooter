# Testing the two game modes and what happens to targets during a run

# General Imports
from random import Random
import unittest
from unittest.mock import patch

# Project Imports
from classes.round import DURATION, FIELD, Round
from classes.targets import TYPES, SuperSmallTarget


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
        self.assertIs(run.shoot(target.rect.topleft), target)
        self.assertEqual(run.score, 50)
        run.targets = [target]
        self.assertIsNone(run.shoot(target.rect.midright))
        self.assertEqual(run.misses, 1)

    def test_target_moves_away_from_last_hit(self):
        run = Round('normal', Random(14))
        for _ in range(25):
            shot = run.targets[0]
            self.assertIs(run.shoot(shot.center), shot)
            self.assertEqual(len(run.targets), 1)
            run.refill()
            remaining, new = run.targets
            self.assertFalse(new.rect.inflate(110, 110).collidepoint(shot.center))
            self.assertFalse(remaining.rect.inflate(76, 76).colliderect(new.rect))
            self.assertEqual(new.lifetime, new.seconds * 1000)

    def test_targets_leave_room_for_the_timer_bar(self):
        run = Round('normal', Random(18))
        for _ in range(60):
            self.assertTrue(all(FIELD.contains(target.rect.inflate(0, 28)) for target in run.targets))
            run.shoot(run.targets[0].center)
            run.refill()

    def test_normal_miss_loses_points(self):
        run = Round('normal')
        run.targets = [SuperSmallTarget((100, 100))]
        run.shoot((100, 100))
        self.assertEqual(run.score, 50)
        self.assertIsNone(run.shoot((599, 599)))
        self.assertEqual((run.outcome, run.points, run.score), ('bust', 50, 0))
        self.assertIsNone(run.shoot((599, 599)))
        run.refill()
        self.assertEqual((run.misses, run.elapsed, run.targets), (1, 0, []))

    def test_earliest_expiration_counts_as_a_miss(self):
        run = Round('normal')
        first, second = run.targets
        first.remaining, second.remaining = 300, 100
        self.assertEqual(run.advance(500), [second])
        self.assertEqual((run.outcome, run.elapsed, run.misses), ('bust', 100, 1))
        self.assertEqual(run.advance(10_000), [])

    def test_timeout_order_including_ties(self):
        for deadline, result in ((99, 'bust'), (100, 'clear'), (101, 'clear')):
            run = Round('normal')
            run.elapsed = DURATION - 100
            run.targets[0].remaining = deadline
            run.advance(220)
            self.assertEqual(run.outcome, result)
            self.assertEqual(run.elapsed, min(DURATION, DURATION - 100 + deadline))

    def test_normal_clear_keeps_points_and_earns_badge(self):
        run = Round('normal')
        run.targets = [SuperSmallTarget((100, 100))]
        run.shoot((100, 100))
        run.advance(DURATION + 500)
        self.assertEqual((run.outcome, run.elapsed, run.score), ('clear', 60_000, 50))
        self.assertEqual(run.badges, {'first', 'clear'})

    def test_expirations_in_one_frame(self):
        run = Round('endless')
        run.targets[0].remaining = run.targets[1].remaining = 200
        self.assertEqual(len(run.advance(201)), 2)
        self.assertEqual(run.misses, 2)
        run.refill()
        run.shoot(run.targets[0].center)
        remaining = run.targets[0].remaining
        run.advance(remaining + 100)
        self.assertEqual(run.elapsed, 201 + remaining)
        self.assertEqual(run.outcome, 'over')
        self.assertGreater(run.score, 0)

    def test_endless_banks_points_on_the_third_miss(self):
        run = Round('endless')
        run.targets = [SuperSmallTarget((200, 200))]
        run.shoot((200, 200))
        for _ in range(2):
            run.shoot((599, 599))
            self.assertIsNone(run.outcome)
        run.shoot((599, 599))
        self.assertEqual((run.outcome, run.score), ('over', 50))

    def test_endless_only_speeds_up_new_targets(self):
        run = Round('endless', Random(17))
        first, second = run.targets
        run.hits = 9
        run.shoot(first.center)
        run.refill()
        self.assertEqual(second.lifetime, second.seconds * 1000)
        replacement = run.targets[-1]
        self.assertEqual(replacement.lifetime, replacement.seconds * 900)
        self.assertEqual(replacement.remaining, replacement.lifetime)

    def test_spawn_bounds_spacing_and_speed_floor(self):
        run = Round('endless', Random(88))
        for count in range(300):
            run.refill()
            old, new = run.targets
            self.assertTrue(FIELD.contains(new.rect.inflate(0, 28)))
            self.assertFalse(new.rect.colliderect(old.rect))
            self.assertEqual(new.lifetime, new.seconds * max(4, 10 - count // 10) * 100)
            run.advance(90)
            run.shoot(old.center)
        self.assertEqual(run.badges, {'first', 'set', 'streak', 'fifty'})

    def test_first_badge_requires_a_hit(self):
        run = Round('endless')
        run.shoot((599, 599))
        self.assertEqual(run.badges, set())
        target = run.targets[0]
        run.shoot(target.center)
        self.assertEqual(run.badges, {'first'})

    def test_full_set_requires_one_of_each_size_in_the_same_run(self):
        run = Round('normal')
        for kind in (*TYPES[:-1], TYPES[0]):
            run.targets = [kind((100, 100))]
            run.shoot((100, 100))
            self.assertEqual(run.badges, {'first'})
        run.targets = [TYPES[-1]((100, 100))]
        run.shoot((100, 100))
        self.assertEqual(run.badges, {'first', 'set'})

    def test_endless_miss_resets_streak_but_keeps_points(self):
        run = Round('endless')
        for _ in range(24):
            run.targets = [SuperSmallTarget((100, 100))]
            run.shoot((100, 100))
        self.assertEqual(run.streak, 24)
        run.shoot((599, 599))
        self.assertEqual(run.streak, 0)
        run.targets = [SuperSmallTarget((100, 100))]
        run.shoot((100, 100))
        self.assertEqual((run.hits, run.score, run.streak), (25, 1250, 1))
        self.assertNotIn('streak', run.badges)
        self.assertIsNone(run.outcome)

    def test_steady_hand_unlocks_on_the_twenty_fifth_consecutive_hit(self):
        run = Round('endless')
        for _ in range(24):
            run.targets = [SuperSmallTarget((100, 100))]
            run.shoot((100, 100))
        self.assertNotIn('streak', run.badges)
        run.targets = [SuperSmallTarget((100, 100))]
        run.shoot((100, 100))
        self.assertIn('streak', run.badges)

    def test_marathon_unlocks_on_the_fiftieth_endless_hit(self):
        for mode in ('normal', 'endless'):
            with self.subTest(mode=mode):
                run = Round(mode)
                for _ in range(49):
                    run.targets = [SuperSmallTarget((100, 100))]
                    run.shoot((100, 100))
                self.assertNotIn('fifty', run.badges)
                run.targets = [SuperSmallTarget((100, 100))]
                run.shoot((100, 100))
                self.assertEqual('fifty' in run.badges, mode == 'endless')
