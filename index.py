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
        self.page = 'home'
        self.running = True
        self.run = None
        self.reason = ''

    def show(self, page):
        self.page = page
        self.view.actions.clear()

    def back(self):
        if self.page == 'home':
            self.running = False
        else:
            self.show('home')

    def action(self, key):
        if key == 'back':
            self.back()
        elif key == 'quit':
            self.running = False
        else:
            self.show(key)

    def click(self, pos):
        for key, rect in self.view.actions.items():
            if rect.collidepoint(pos):
                self.action(key)
                return

    def handle(self, event, viewport):
        if event.type == pg.QUIT:
            self.running = False
        elif event.type == pg.KEYDOWN:
            if event.key == pg.K_ESCAPE:
                self.back()
        elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            if viewport.collidepoint(event.pos):
                self.click(event.pos)

    def draw(self, mouse):
        self.view.draw(self, mouse)

    def step(self, dt, events, viewport):
        previous_page = self.page
        for event in events:
            # Ignore clicks that were queued for the previous screen.
            if self.page != previous_page and event.type == pg.MOUSEBUTTONDOWN:
                continue
            self.handle(event, viewport)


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
            game.draw(pg.mouse.get_pos())
            pg.display.get_surface().blit(game.canvas, viewport)
            pg.display.flip()
    finally:
        lettering.cache_clear()
        font.cache_clear()
        pg.quit()


if __name__ == '__main__':
    main()
