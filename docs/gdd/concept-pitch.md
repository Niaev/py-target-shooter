# Py Target Shooter - Game Design Concept and Pitch

## High Level Design

### Concept

Shoot targets with the mouse, earn points, and beat your own score. Two square targets appear at a time. The big red one is easier to hit and gives one point. The smallest one gives fifty points and disappears sooner.

### Genre and Target Audience

Single-player, 2D point-and-click arcade shooter for desktop players looking for a quick game.

### Unique Selling Points

Pick between a one-minute run that you have to finish without missing, or an Endless run that gets faster as you hit more targets. Play offline, try to beat your best scores, and find the secret in the title screen.

## Product Design

### Player Experience and Game POV

The mouse controls a crosshair against a concrete-grey wall. Left-click a target to score its points. A shot on the wall or a target that disappears counts as a miss.

### Visual and Audio Style

PyGame draws the square targets, crosshair, and logo in code. Targets use different colors and sizes. Point popups and short arcade sounds show what happened to each shot.

### Game World Fiction

There is no world or fiction. Just targets to shoot.

### Platform and Technology

Desktop game made with Python and pygame-ce. Scores, badges, and settings are saved locally.

## Detailed & Game Systems Design

- **Normal** gives the player 60 seconds. One miss ends the run and takes away its points.
- **Endless** gets faster every ten hits. The third miss ends the run and the player keeps its points.

See the [Game Design Document](detailed-gdd.md) for the target values, controls, and records.
