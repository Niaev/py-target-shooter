# Trying the menus, pause screen, and results without waiting for a full run

# General Imports
from pathlib import Path
from tempfile import TemporaryDirectory

# PyGame Imports
import pygame as pg

# Project Imports
from classes.art import font, lettering
from classes.profile import Profile
from index import Game, SIZE, logical_pos


def preview(game, key):
    if key == pg.K_F2:
        game.start('normal')
    elif key == pg.K_F3:
        game.start('endless')
        game.show('paused')
    elif key == pg.K_F4:
        game.start('normal')
        game.reason = 'Off target'
        game.run.miss()
        game.finish()
    else:
        game.show({
            pg.K_F1: 'home', pg.K_F5: 'records', pg.K_F6: 'badges',
            pg.K_F7: 'options', pg.K_F8: 'credits',
        }[key])


def main():
    pg.mixer.pre_init(44100, -16, 1, 512)
    pg.init()
    pg.display.set_mode(SIZE)
    pg.display.set_caption('Target Shooter: The Game - Arcade Screens')
    timer = pg.time.Clock()
    print('F1 Title, F2 Ready, F3 Paused, F4 Results, F5 Records, F6 Badges, F7 Options, F8 Credits')

    # Keep demo scores and settings in a temporary profile.
    with TemporaryDirectory() as directory:
        game = Game(Profile(Path(directory) / 'profile.json'))
        viewport = pg.Rect((0, 0), SIZE)
        while game.running:
            dt = timer.tick(60)
            events = []
            for event in pg.event.get():
                if event.type == pg.KEYDOWN and pg.K_F1 <= event.key <= pg.K_F8:
                    preview(game, event.key)
                else:
                    events.append(event)
            game.step(dt, events, viewport)
            screen = pg.display.get_surface()
            viewport = game.canvas.get_rect().fit(screen.get_rect())
            game.draw(logical_pos(pg.mouse.get_pos(), viewport))
            screen.fill('black')
            pg.transform.scale(game.canvas, viewport.size, screen.subsurface(viewport))
            pg.display.flip()

    lettering.cache_clear()
    font.cache_clear()
    pg.quit()


if __name__ == '__main__':
    main()
