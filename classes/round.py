# General Imports
import random

# PyGame Imports
import pygame as pg

# Project Imports
from classes.targets import TYPES

FIELD = pg.Rect(0, 80, 600, 520)
DURATION = 60_000
MODES = ('normal', 'endless')
BADGES = {
    'first': ('First pop', 'Hit your first target'),
    'set': ('Full set', 'Hit all four sizes in one run'),
    'streak': ('Steady hand', 'Hit 25 in a row'),
    'clear': ('Clean minute', 'Finish Normal without a miss'),
    'fifty': ('Marathon', 'Hit 50 in Endless'),
    'secret': ('Double take', 'Hit both targets in the title'),
}


class Round:
    """Keep the targets, score, and timers for one run. Times are in milliseconds."""

    def __init__(self, mode, rng=None):
        if mode not in MODES:
            raise ValueError(mode)
        self.mode = mode
        self.rng = rng or random.Random()
        self.limit = 1 if mode == 'normal' else 3
        self.elapsed = self.points = self.hits = self.streak = self.misses = 0
        self.sizes = set()
        self.badges = set()
        self.targets = []
        self.last_center = None
        self.outcome = None
        self.refill()

    @property
    def score(self):
        return 0 if self.outcome == 'bust' else self.points

    def refill(self):
        # Wait until the frame has handled all clicks before replacing targets.
        while not self.outcome and len(self.targets) < 2:
            kind = self.rng.choices(TYPES, weights=(4, 3, 2, 1))[0]
            target = kind((0, 0))
            # Leave room at the edges for the largest target and its timer bar.
            bounds = FIELD.inflate(-96, -96)
            # Keep the new target away from the others and the last target.
            while True:
                center = (self.rng.randrange(bounds.left, bounds.right),
                          self.rng.randrange(bounds.top, bounds.bottom))
                target.rect.center = center
                if self.last_center and target.rect.inflate(110, 110).collidepoint(self.last_center):
                    continue
                if all(not other.rect.inflate(76, 76).colliderect(target.rect)
                       for other in self.targets):
                    break
            target.center = center
            if self.mode == 'endless':
                speed_step = min(6, self.hits // 10)
                target.lifetime = target.seconds * (10 - speed_step) * 100
            target.remaining = target.lifetime
            self.targets.append(target)

    def miss(self):
        self.streak = 0
        self.misses += 1
        if self.misses == self.limit:
            self.outcome = 'bust' if self.mode == 'normal' else 'over'

    def shoot(self, pos):
        if self.outcome or not FIELD.collidepoint(pos):
            return None
        for target in self.targets:
            if target.rect.collidepoint(pos):
                self.targets.remove(target)
                self.last_center = target.center
                self.points += target.points
                self.hits += 1
                self.streak += 1
                self.sizes.add(type(target))
                self.badges.add('first')
                if len(self.sizes) == len(TYPES):
                    self.badges.add('set')
                if self.streak == 25:
                    self.badges.add('streak')
                if self.mode == 'endless' and self.hits == 50:
                    self.badges.add('fifty')
                return target
        self.miss()
        return None

    def advance(self, dt):
        if self.outcome:
            return []
        # Check the earliest target first if more than one expires in this frame.
        # The Normal timer wins a tie with a target.
        left = DURATION - self.elapsed if self.mode == 'normal' else None
        step = min(left, dt) if left is not None else dt
        expired = []
        for target in sorted(self.targets, key=lambda t: t.remaining):
            if target.remaining > step or target.remaining == left:
                break
            expired.append(target)
            self.last_center = target.center
            self.targets.remove(target)
            self.miss()
            if self.outcome:
                self.elapsed += target.remaining
                return expired
        self.elapsed += step
        for target in self.targets:
            target.remaining -= step
        if step == left:
            self.outcome = 'clear'
            self.badges.add('clear')
        return expired
