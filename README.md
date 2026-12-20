# Py Target Shooter

A desktop arcade game made with PyGame. Shoot the squares before they disappear. Smaller targets are worth more points.

- **Normal** gives you 60 seconds. One miss ends the run and wipes the score.
- **Endless** gets faster every ten hits. You keep your score when the third miss ends the run.

## Play

Use Python 3.10 or later. From the project root on Linux or macOS:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r reqs.txt
.venv/bin/python index.py
```

On Windows, create the environment with `py -m venv .venv` and use `.venv\Scripts\python.exe` in the next two commands.

Left-click to shoot. **Esc** pauses, resumes, or goes back. It quits from the title screen. **M** toggles sound and **F11** toggles fullscreen.

Records shows the best five scores per mode, the last five runs, and six badges. The game saves these and the options in `~/.py-target-shooter/profile.json`.

## Tests

Run the automated tests with `.venv/bin/python -m unittest discover -s tests -v`. They use PyGame's dummy video and audio drivers.

The interactive tests can be run from the project root on Linux or macOS:

```sh
PYTHONPATH=. .venv/bin/python tests/arcade_targets.py
PYTHONPATH=. .venv/bin/python tests/arcade_feedback.py
PYTHONPATH=. .venv/bin/python tests/arcade_screens.py
```

- **Arcade targets** uses **1** for Normal and **2** for Endless. Click to hit targets or miss on the wall.
- **Hit feedback** lets you try each point value and the miss sound. Use **E** to toggle the hit particles.
- **Arcade screens** uses **F1–F8** to jump between screens. It uses a temporary profile for scores and settings.

[Concept pitch](docs/gdd/concept-pitch.md) · [Game Design Document](docs/gdd/detailed-gdd.md)
