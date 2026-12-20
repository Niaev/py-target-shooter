# General Imports
import math

# PyGame Imports
import pygame as pg

# Project Imports
from classes.art import (
    BLUE, DARK_RED, INK, MUTED, PAPER, RED, SLATE, YELLOW,
    box, button, crosshair, icon, panel, stripes, text, wall,
)
from classes.logo import Logo
from classes.round import BADGES, DURATION, FIELD
from classes.targets import TYPES


def clock(ms):
    minutes, seconds = divmod(ms // 1000, 60)
    return f"{minutes:02}:{seconds:02}"


def title_art():
    art = pg.transform.scale(Logo(0).image, (400, 216))
    with pg.PixelArray(art) as pixels:
        pixels.replace(pg.Color('black'), pg.Color(INK))
    shadow = pg.mask.from_surface(art).to_surface(setcolor='#97a2a2', unsetcolor=None)
    image = pg.Surface((404, 222), pg.SRCALPHA)
    image.blit(shadow, (4, 6))
    image.blit(art, (0, 0))
    return image


class Screens:
    """Draw the current screen and keep the rectangles for its controls."""

    def __init__(self, surface):
        self.canvas = surface
        self.wall = wall()
        self.logo = title_art()
        self.samples = [kind((0, 0)) for kind in TYPES]
        self.actions = {}

    def draw(self, game, mouse):
        # Only the controls drawn on this screen should accept clicks.
        self.actions.clear()
        self.mouse = mouse
        self.profile = game.profile
        s = self.canvas
        s.blit(self.wall, (0, 0))
        if game.page in ('playing', 'ready', 'paused'):
            self.playfield(game)
        else:
            getattr(self, game.page)(game)
        if game.page != 'playing' and game.page != 'ready':
            if self.profile.warning and game.page in ('home', 'options', 'records', 'results'):
                y = 514 if game.page == 'home' else 565
                box(s, DARK_RED, 0, y, 600, 35)
                text(s, self.profile.warning, 300, y + 17, 32, PAPER)
            elif game.toast and game.page == 'home':
                box(s, INK, 148, 552, 304, 46)
                text(s, 'Badge!  ' + game.toast, 300, 577, 32, YELLOW, width=288)
            elif game.toast and game.page in ('results', 'paused'):
                box(s, INK, 0, 554, 600, 46)
                text(s, 'Badge!  ' + game.toast, 300, 577, 32, YELLOW, width=540)
        if game.page == 'playing' and FIELD.collidepoint(mouse):
            crosshair(s, mouse)

    def control(self, action, label, rect, primary=False, symbol=None, size=40):
        rect = pg.Rect(rect)
        self.actions[action] = rect
        button(self.canvas, rect, label, rect.collidepoint(self.mouse), primary, symbol, size)

    def header(self, title, badges=False):
        s = self.canvas
        box(s, INK, 0, 0, 600, 80)
        box(s, RED, 0, 76, 600, 4)
        self.control('back', '', (18, 12, 60, 48), symbol='back')
        text(s, title, 300, 37, 48, PAPER)
        if badges:
            self.control('badges', '', (522, 12, 60, 48), symbol='star')
        else:
            stripes(s, 525, 31, 4, SLATE)

    def home(self, game):
        s = self.canvas
        s.blit(self.logo, (100, 34))
        for i, color in enumerate((RED, BLUE)):
            rect = pg.Rect(284 + i * 48, 210, 40, 40)
            if i in game.logo_hits:
                continue
            self.actions[f"logo{i}"] = rect
            pg.draw.rect(s, '#97a2a2', rect.move(4, 6))
            pg.draw.rect(s, color, rect)
            pg.draw.rect(s, PAPER, rect.inflate(-16, -16))
            pg.draw.rect(s, color, rect.inflate(-32, -32))
            if rect.collidepoint(self.mouse):
                pg.draw.rect(s, PAPER, rect.inflate(6, 6), 2)
        for x, y, w in ((383, 104, 80), (383, 120, 116), (383, 136, 56)):
            box(s, RED, x, y, w, 8)
        box(s, RED, 132, 66, 8, 8)
        if self.profile.effects and game.intro < 1200:
            # Move the crosshair over both O's while the menu is already active.
            t = game.intro
            if t < 420:
                offset = round(360 * (1 - t / 420) ** 2)
                pos = (304 - offset, 230 + offset)
            elif t < 850:
                pos = (304 + max(0, min(48, (t - 560) // 3)), 230)
            else:
                offset = round(360 * ((t - 850) / 350) ** 2)
                pos = (352 + offset, 230 + offset)
            crosshair(s, pos)
        self.control('modes', 'START', (120, 292, 360, 68), True, 'play', 56)
        self.control('records', 'RECORDS', (120, 378, 360, 56), symbol='cup')
        self.control('options', 'OPTIONS', (120, 452, 172, 54), size=36)
        self.control('credits', 'CREDITS', (308, 452, 172, 54), size=36)
        box(s, INK, 0, 550, 600, 50)
        self.actions['sound'] = pg.Rect(0, 550, 165, 50)
        self.actions['quit'] = pg.Rect(456, 550, 144, 50)
        for action, label, x in (('sound', 'ON' if self.profile.sound else 'OFF', 76),
                                  ('quit', 'QUIT', 544)):
            color = YELLOW if self.actions[action].collidepoint(self.mouse) else PAPER
            text(s, label, x, 575, 32, color)
            if action == 'sound':
                icon(s, 'sound' if self.profile.sound else 'silent', 30, 575, color)
        stripes(s, 227, 569, 10, SLATE)

    def modes(self, game):
        self.header('CHOOSE MODE', badges=True)
        s = self.canvas
        for i, (mode, symbol, rule, risk) in enumerate((
            ('normal', 'clock', 'Survive 60 seconds', 'One miss wipes your score'),
            ('endless', 'infinity', 'Third miss ends the run', 'Targets fade faster as you go'),
        )):
            y = 110 + 155 * i
            self.control(mode, '', (46, y, 508, 132), i == 0)
            icon(s, symbol, 99, y + 62, PAPER, 6)
            text(s, mode.upper(), 150, y + 32, 44, PAPER, 'left')
            text(s, rule, 150, y + 68, 32, PAPER, 'left')
            text(s, risk, 150, y + 97, 30, PAPER, 'left', 386)
        text(s, 'A stray click or a timeout counts as a miss', 300, 432, 32, width=560)
        for i, target in enumerate(self.samples):
            x = 97 + 135 * i
            s.blit(target.image, target.image.get_rect(center=(x, 500)))
            text(s, f"+{target.points}", x, 557, 36)

    def options(self, game):
        self.header('OPTIONS')
        for i, (key, value) in enumerate((('sound', self.profile.sound),
                                          ('effects', self.profile.effects),
                                          ('fullscreen', self.profile.fullscreen))):
            y = 142 + i * 100
            self.control(key, '', (74, y, 452, 72))
            text(self.canvas, key.upper(), 102, y + 34, 40, PAPER, 'left')
            text(self.canvas, 'ON' if value else 'OFF', 494, y + 34, 40,
                 YELLOW if value else PAPER, 'right')
        text(self.canvas, 'F11  Fullscreen     M  Sound', 300, 480, 32)
        text(self.canvas, 'ESC  Pause or go back', 300, 517, 32)

    def credits(self, game):
        self.header('CREDITS')
        s = self.canvas
        panel(s, pg.Rect(60, 130, 480, 380))
        for i, (label, name) in enumerate((('ORIGINAL GAME', 'Tiago Andrade / Niaev'),
                                           ('TYPEFACE', 'pixeldroid Console'),
                                           ('BUILT WITH', 'Python + pygame-ce'))):
            text(s, label, 300, 184 + i * 105, 32, DARK_RED)
            text(s, name, 300, 224 + i * 105, 44)
        text(s, 'Thanks for playing!', 300, 550, 32)

    def records(self, game):
        self.header('RECORDS')
        s = self.canvas
        for i, key in enumerate(('normal', 'endless', 'recent')):
            self.control('tab_' + key, key.upper(), (30 + 182*i, 107, 174, 50),
                         game.tab == key, size=36)
        recent = game.tab == 'recent'
        board = self.profile.recent if recent else self.profile.boards[game.tab]
        panel(s, pg.Rect(30, 186, 540, 288))
        for x, label in zip((116, 254, 374, 492), ('MODE' if recent else 'RANK', 'SCORE', 'HITS', 'TIME')):
            text(s, label, x, 216, 32, MUTED)
        box(s, INK, 52, 237, 496, 3)
        if not board:
            text(s, 'No runs yet', 300, 329, 40)
            text(s, 'Finish a round to post a score', 300, 371, 32, MUTED)
        for i, row in enumerate(board):
            y = 265 + 44 * i
            bust = row['outcome'] == 'bust'
            values = (row['mode'].upper() if recent else f"#{i+1}",
                      'BUST' if bust else row['score'], row['hits'], clock(row['elapsed']))
            for x, value in zip((116, 254, 374, 492), values):
                text(s, value, x, y, 32, DARK_RED if bust else INK, width=112)
        self.control('badges', f"BADGES  {len(self.profile.badges)}/{len(BADGES)}",
                     (111, 498, 378, 56), symbol='star')

    def badges(self, game):
        self.header('BADGES')
        s = self.canvas
        for i, (key, (title, rule)) in enumerate(BADGES.items()):
            y = 102 + 79 * i
            unlocked = key in self.profile.badges
            panel(s, pg.Rect(36, y, 528, 66), PAPER if unlocked else '#dce1db')
            box(s, INK, 50, y + 12, 44, 42)
            icon(s, 'star' if unlocked else 'lock', 72, y + 32, YELLOW if unlocked else PAPER)
            if key == 'secret' and not unlocked:
                title, rule = '???', 'Look closely at the title'
            text(s, title.upper(), 114, y + 21, 34, DARK_RED if unlocked else INK, 'left')
            text(s, rule, 114, y + 45, 30, MUTED, 'left')

    def results(self, game):
        run = game.run
        s = self.canvas
        self.header({'bust': 'BUST!', 'clear': "TIME'S UP!", 'over': 'GAME OVER'}[run.outcome])
        panel(s, pg.Rect(54, 114, 492, 272))
        text(s, run.mode.upper(), 300, 148, 36, MUTED)
        text(s, run.score, 300, 202, 112, INK, width=420)
        if run.outcome == 'bust':
            message = game.reason
            if run.points:
                message += f"  -{run.points} " + ('point' if run.points == 1 else 'points')
        elif game.new_best:
            message = 'NEW PERSONAL BEST!'
        else:
            message = 'Minute cleared!' if run.outcome == 'clear' else 'Three misses'
        text(s, message, 300, 259, 36, DARK_RED, width=440)
        box(s, '#bcc5bd', 80, 288, 440, 3)
        for x, label, value in ((148, 'HITS', run.hits), (300, 'TIME', clock(run.elapsed)),
                                (452, 'BEST', self.profile.best(run.mode))):
            text(s, label, x, 317, 30, MUTED)
            text(s, value, x, 352, 40, width=136)
        self.control('retry', 'TRY AGAIN', (90, 412, 420, 60), True, 'play')
        self.control('modes', 'MODES', (90, 490, 202, 54))
        self.control('home', 'MENU', (308, 490, 202, 54))

    def playfield(self, game):
        s = self.canvas
        run = game.run
        normal = run.mode == 'normal'
        time = DURATION - run.elapsed if normal else run.elapsed
        box(s, INK, 0, 0, 600, 80)
        for x, label in ((80, 'TIME'), (423, 'MISSES')):
            text(s, label, x, 20, 32, '#bdc9d3')
        if game.toast and game.page == 'playing':
            icon(s, 'star', 166, 20, YELLOW, 2)
            text(s, game.toast.upper(), 255, 20, 30, YELLOW, width=146)
        else:
            text(s, 'SCORE', 246, 20, 32, '#bdc9d3')
        # Round up in Normal so the timer only shows zero when time is up.
        text(s, clock(time + 999 if normal else time), 80, 51, 44,
             YELLOW if normal and time <= 10000 else PAPER, width=148)
        text(s, run.points, 246, 51, 52, PAPER, width=156)
        for i in range(run.limit):
            x = 423 + (2*i - run.limit + 1) * 16
            pg.draw.rect(s, RED if i < run.misses else '#a8b5c5', (x - 11, 40, 22, 22), 3)
            if i < run.misses:
                for d in range(-2, 3):
                    for sign in (-1, 1):
                        box(s, RED, x + d*2 - 2, 49 + sign*d*2, 4, 4)
        self.control('pause', '', (520, 13, 60, 48), symbol='pause')
        if normal:
            box(s, RED, 0, 76, 600 * time // DURATION, 4)
        if game.page == 'playing':
            game.feedback.draw(s)
            for target in run.targets:
                r = target.rect
                age = target.lifetime - target.remaining
                if self.profile.effects and age < 150:
                    gap = 6 + (150 - age) // 5
                    pg.draw.rect(s, PAPER, r.inflate(gap, gap), 3)
                pg.draw.rect(s, '#899496', r.move(4, 4))
                if target.remaining < 900 and (not self.profile.effects or target.remaining % 300 < 150):
                    pg.draw.rect(s, RED, r.inflate(10, 10), 3)
                s.blit(target.image, r)
                pg.draw.rect(s, INK, r, 1)
                fraction = target.remaining / target.lifetime
                bar = pg.Rect(0, r.bottom + 8, max(36, r.w), 6)
                bar.centerx = r.centerx
                pg.draw.rect(s, '#919c9c', bar)
                box(s, RED if fraction < .25 else INK, bar.x, bar.y, math.ceil(bar.w * fraction), 6)
            return
        if game.page == 'paused':
            panel(s, pg.Rect(75, 146, 450, 374))
            text(s, 'PAUSED', 300, 204, 56)
            self.control('resume', 'RESUME', (124, 253, 352, 62), True, 'play')
            self.control('retry', 'RESTART', (124, 340, 352, 56))
            self.control('home', 'MAIN MENU', (124, 420, 352, 56))
        else:
            panel(s, pg.Rect(102, 231, 396, 186))
            text(s, run.mode.upper(), 300, 277, 40)
            text(s, math.ceil(game.ready / 500), 300, 352, 144, DARK_RED)
