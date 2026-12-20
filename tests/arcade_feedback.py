# Trying each hit sound and popup from one screen

# PyGame Imports
import pygame as pg

# Project Imports
from classes.art import crosshair, font, lettering, text, wall
from classes.feedback import Feedback
from classes.round import FIELD
from classes.sound import sounds
from classes.targets import TYPES


def main():
    pg.mixer.pre_init(44100, -16, 1, 512)
    pg.init()
    screen = pg.display.set_mode((600, 600))
    pg.display.set_caption('Target Shooter: The Game - Hit Feedback')
    timer = pg.time.Clock()
    background = wall()
    cues = sounds()
    feedback = Feedback()
    targets = [kind((120 + 120 * i, 300)) for i, kind in enumerate(TYPES)]
    effects = True
    running = True

    while running:
        feedback.advance(timer.tick(60))
        for event in pg.event.get():
            if event.type == pg.QUIT:
                running = False
            elif event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    running = False
                elif event.key == pg.K_e:
                    effects = not effects
            elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                if FIELD.collidepoint(event.pos):
                    target = next((item for item in targets if item.rect.collidepoint(event.pos)), None)
                    feedback.add(event.pos, target, effects)
                    cue = cues.get(target.points if target else 'miss')
                    if cue:
                        cue.play()

        screen.blit(background, (0, 0))
        text(screen, 'Click a target or the wall', 300, 27)
        state = 'ON' if effects else 'OFF'
        text(screen, f'E  Effects {state}     Esc  Quit', 300, 58)
        for target in targets:
            screen.blit(target.image, target.rect)
            text(screen, f'+{target.points}', target.center[0], 352)
        feedback.draw(screen)
        mouse = pg.mouse.get_pos()
        pg.mouse.set_visible(not FIELD.collidepoint(mouse))
        if FIELD.collidepoint(mouse):
            crosshair(screen, mouse)
        pg.display.flip()

    lettering.cache_clear()
    font.cache_clear()
    pg.quit()


if __name__ == '__main__':
    main()
