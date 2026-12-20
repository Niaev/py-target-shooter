# PyGame Imports
import pygame as pg

# Project Imports
from classes.art import ROOT, INK, font, lettering
from classes.feedback import Feedback
from classes.profile import Profile
from classes.round import BADGES, FIELD, MODES, Round
from classes.screens import Screens
from classes.sound import sounds

SIZE = (600, 600)


class Game:
    """Handle input and move between the screens of the game."""

    def __init__(self, profile):
        self.profile = profile
        self.canvas = pg.Surface(SIZE)
        self.view = Screens(self.canvas)
        self.cues = sounds()
        self.page = 'home'
        self.running = True
        self.run = None
        self.tab = 'normal'
        self.badge_parent = 'records'
        self.logo_hits = set()
        self.logo_timer = 0
        self.intro = 0
        self.toast = ''
        self.toast_timer = 0
        self.feedback = Feedback()
        self.reason = ''
        if self.profile.fullscreen:
            self.set_fullscreen(True)

    def set_fullscreen(self, enabled):
        try:
            if enabled:
                pg.display.set_mode((0, 0), pg.FULLSCREEN)
            else:
                pg.display.set_mode(SIZE)
        except pg.error:
            pg.display.set_mode(SIZE)
            enabled = False
        self.profile.fullscreen = enabled

    def play(self, cue):
        if self.profile.sound and cue in self.cues:
            self.cues[cue].play()

    def show(self, page):
        self.page = page
        self.view.actions.clear()
        pg.mouse.set_visible(page != 'playing')

    def start(self, mode):
        self.run = Round(mode)
        self.reason = ''
        self.toast = ''
        self.feedback = Feedback()
        self.countdown()

    def countdown(self):
        self.show('ready')
        self.ready = 1500
        self.play('ready')

    def unlock(self, badges):
        earned = badges - self.profile.badges
        if earned:
            self.profile.badges.update(earned)
            self.profile.save()
            names = [title for key, (title, _) in BADGES.items() if key in earned]
            self.toast = ' + '.join(names)
            self.toast_timer = 2300
            self.play('badge')

    def finish(self):
        self.new_best = self.run.score > self.profile.best(self.run.mode)
        self.profile.record(self.run)
        self.play('clear' if self.run.outcome == 'clear' else 'over')
        self.show('results')

    def advance(self, dt):
        self.intro += dt
        if self.logo_hits:
            self.logo_timer -= dt
            if self.logo_timer <= 0:
                self.logo_hits.clear()
        if self.toast:
            self.toast_timer -= dt
            if self.toast_timer <= 0:
                self.toast = ''
        if self.page == 'ready':
            before = (self.ready - 1) // 500
            self.ready -= dt
            if self.ready <= 0:
                self.show('playing')
                self.play('go')
            elif (self.ready - 1) // 500 != before:
                self.play('ready')
        elif self.page == 'playing':
            self.feedback.advance(dt)
            for target in self.run.advance(dt):
                self.reason = 'Target expired'
                self.feedback.add(target.center, None, self.profile.effects)
                self.play('miss')
            if self.run.outcome:
                self.unlock(self.run.badges)
                self.finish()

    def back(self):
        if self.page == 'home':
            self.running = False
        elif self.page in ('playing', 'ready'):
            self.show('paused')
        elif self.page == 'paused':
            self.countdown()
        elif self.page == 'badges':
            self.show(self.badge_parent)
        else:
            self.show('home')

    def action(self, key):
        if key in MODES:
            self.start(key)
        elif key == 'retry':
            self.start(self.run.mode)
        elif key == 'resume':
            self.countdown()
        elif key == 'pause':
            self.show('paused')
        elif key == 'back':
            self.back()
        elif key == 'quit':
            self.running = False
        elif key == 'badges':
            self.badge_parent = self.page
            self.show('badges')
        elif key.startswith('tab_'):
            self.tab = key[4:]
        elif key.startswith('logo'):
            index = int(key[-1])
            self.intro = 1500
            self.logo_hits.add(index)
            self.play((1, 5)[index])
            self.logo_timer = 4000
            if len(self.logo_hits) == 2:
                self.unlock({'secret'})
                self.logo_timer = 900
            return
        elif key in ('sound', 'effects'):
            setattr(self.profile, key, not getattr(self.profile, key))
            self.profile.save()
            if not self.profile.sound:
                for cue in self.cues.values():
                    cue.stop()
        elif key == 'fullscreen':
            self.set_fullscreen(not self.profile.fullscreen)
            self.profile.save()
        else:
            self.show(key)
        self.play('tap')

    def click(self, pos):
        if self.page == 'playing' and FIELD.collidepoint(pos):
            target = self.run.shoot(pos)
            self.feedback.add(pos, target, self.profile.effects)
            if target:
                self.play(target.points)
                self.unlock(self.run.badges)
            else:
                self.reason = 'Off target'
                self.play('miss')
            if self.run.outcome:
                self.finish()
            return
        for key, rect in self.view.actions.items():
            if rect.collidepoint(pos):
                self.action(key)
                return

    def handle(self, event, viewport):
        if event.type == pg.QUIT:
            self.running = False
        elif event.type == pg.WINDOWFOCUSLOST and self.page in ('playing', 'ready'):
            self.show('paused')
        elif event.type == pg.KEYDOWN:
            if event.key == pg.K_ESCAPE:
                self.back()
            elif event.key == pg.K_m:
                self.action('sound')
            elif event.key == pg.K_F11:
                self.action('fullscreen')
        elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            if viewport.collidepoint(event.pos):
                self.click(logical_pos(event.pos, viewport))

    def draw(self, mouse):
        if self.page == 'playing':
            pg.mouse.set_visible(not FIELD.collidepoint(mouse))
        self.view.draw(self, mouse)

    def step(self, dt, events, viewport):
        previous_page = self.page
        self.advance(dt)
        for event in events:
            # Ignore clicks that were queued for the previous screen.
            if self.page != previous_page and event.type == pg.MOUSEBUTTONDOWN:
                continue
            self.handle(event, viewport)
        if self.page == 'playing':
            self.run.refill()


def logical_pos(pos, viewport):
    """Convert a window position to the 600 by 600 game screen."""

    return ((pos[0] - viewport.x) * 600 // viewport.w,
            (pos[1] - viewport.y) * 600 // viewport.h)


def main():
    pg.mixer.pre_init(44100, -16, 1, 512)
    pg.init()
    try:
        pg.display.set_caption('Py Target Shooter')
        pg.display.set_icon(pg.image.load(ROOT / 'data/imgs/icon.png'))
        pg.display.set_mode(SIZE)
        timer = pg.time.Clock()
        game = Game(Profile())
        viewport = pg.Rect((0, 0), SIZE)
        while game.running:
            game.step(timer.tick(60), pg.event.get(), viewport)
            screen = pg.display.get_surface()
            # Keep the game square even if the fullscreen display is wider.
            viewport = game.canvas.get_rect().fit(screen.get_rect())
            game.draw(logical_pos(pg.mouse.get_pos(), viewport))
            if screen.get_size() == SIZE:
                screen.blit(game.canvas, viewport)
            else:
                screen.fill(INK)
                pg.transform.scale(game.canvas, viewport.size, screen.subsurface(viewport))
            pg.display.flip()
    finally:
        lettering.cache_clear()
        font.cache_clear()
        pg.quit()


if __name__ == '__main__':
    main()
