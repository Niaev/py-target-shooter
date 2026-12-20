# Py Target Shooter - Game Design Document

## High Level Design

A run takes place on a single wall. The player decides which of the two targets to shoot first by looking at its size, point value, and remaining time.

## Detailed & Game Systems Design

### Core Loop

1. Choose Normal or Endless. The run starts after a short countdown.
2. Move the mouse to aim and left-click to shoot. Any part of the square, including its white rings, awards the full points.
3. Empty spaces get new targets in random positions. Keep targets apart and leave room for the time bars below them.
4. Shots on the wall and targets that expire count as misses. The HUD sits above the wall and its clicks don't count as shots.
5. At the end of the run, show the score, hits, time, and personal best. The player can try again, pick a mode, or go back to the main menu.

### Targets

| Target | Size | Points | Time on screen | Chance |
| --- | ---: | ---: | ---: | ---: |
| Big red | 60 × 60 px | 1 | 10 s | 40% |
| Medium blue | 50 × 50 px | 5 | 7 s | 30% |
| Small gold | 36 × 36 px | 20 | 5 s | 20% |
| Smallest pink | 18 × 18 px | 50 | 3 s | 10% |

The bar under a target shrinks as its time runs out. Hits show the points above the shot, with higher notes for smaller targets. A miss shows a popup and plays a lower sound. With effects enabled, targets gain an outline on arrival and flash when they are close to expiring, and shots scatter pixels on the wall.

### Game Modes

**Normal.** Start with 60 seconds. The first miss ends the run and sets the score to zero. The result shows the reason and any points lost. A clean run keeps its score. If the run timer and a target reach zero at the same time, the run finishes cleanly.

**Endless.** Count time up from zero. Each ten hits reduces the starting lifetime of new targets by another 10% of their base time. At 60 hits, new targets reach the minimum lifetime of 40%. The third miss ends the run and saves the score.

### Interactivity

Escape, the pause button, and loss of window focus can pause a run. Pausing freezes the run timer and its targets. Resume starts a new countdown. Restart or Main Menu abandons the old run without posting a score.

The Options screen toggles sound, effects, and fullscreen. **M** toggles sound and **F11** toggles fullscreen from any screen.

### Objectives and Progression

Records shows the five best scores for each mode. The newer result comes first if scores tie. Recent shows the last five finished runs, including Normal busts. Busts only appear in Recent.

Badges track the first hit, all four target sizes in one run, a streak of 25 hits, a Normal clear, and 50 hits in Endless. There is also a badge for hitting both targets in the title before they reset. Earned badges stay unlocked even if the run ends in a bust.

Keep scores, badges, and options in the local profile. The credits list the original game, the typeface, and the tools used to build it.

## Product Design

The game uses a 600 × 600 canvas with concrete-grey tiles, the square crosshair, the original logo, and pixeldroid Console type. The wall stays quiet so the smallest target is easy to see. Sound effects are generated when the game starts.
