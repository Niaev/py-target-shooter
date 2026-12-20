# Trying the new target sizes, positions, and lifetimes without the menus

# PyGame Imports
import pygame as pg

# Project Imports
from classes.round import DURATION, FIELD, Round


def main():
    pg.init()
    screen = pg.display.set_mode((600, 600))
    pg.display.set_caption('Target Shooter: The Game - Arcade Targets')
    timer = pg.time.Clock()
    font = pg.font.Font(None, 26)
    run = Round('normal')
    running = True

    while running:
        run.advance(timer.tick(60))
        for event in pg.event.get():
            if event.type == pg.QUIT:
                running = False
            elif event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    running = False
                elif event.key == pg.K_1:
                    run = Round('normal')
                elif event.key == pg.K_2:
                    run = Round('endless')
            elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                run.shoot(event.pos)

        # Refill after the clicks, just like in the game.
        run.refill()
        screen.fill('grey')
        pg.draw.rect(screen, 'black', (0, 0, FIELD.width, FIELD.top))
        seconds = (DURATION - run.elapsed if run.mode == 'normal' else run.elapsed) / 1000
        status = run.outcome or f'{seconds:.1f} s'
        score = f'{run.mode.title()}   {status}   Score {run.score}   Misses {run.misses}/{run.limit}'
        screen.blit(font.render('1 Normal     2 Endless     Esc Quit', False, 'white'), (15, 15))
        screen.blit(font.render(score, False, 'white'), (15, 45))
        for target in run.targets:
            screen.blit(target.image, target.rect)
            left = target.rect.width * target.remaining // target.lifetime
            pg.draw.rect(screen, 'black', (target.rect.left, target.rect.bottom + 8, left, 5))
        pg.display.flip()

    pg.quit()


if __name__ == '__main__':
    main()
