# General Imports
from array import array
import math

# PyGame Imports
import pygame as pg


def synth(notes, rate, channels):
    samples = array('h')
    for hz, duration in notes:
        count = int(rate * duration)
        for i in range(count):
            phase = (i * hz / rate) % 1
            wave = 1 - 4 * abs(phase - 0.5)
            # Bring the note in quickly and fade it to avoid a hard click.
            envelope = min(1, i / (rate * 0.003)) * (1 - i / count) ** 1.5
            value = int(6200 * envelope * (wave + math.copysign(0.18, wave)))
            for _ in range(channels):
                samples.append(value)
    return pg.mixer.Sound(buffer=samples)


def sounds():
    audio = pg.mixer.get_init()
    # The samples from synth are signed 16-bit values.
    if not audio or audio[1] != -16:
        return {}
    rate, _, channels = audio
    cues = {
        'tap': [(490, .055)],
        'ready': [(350, .09)],
        'go': [(720, .18)],
        'miss': [(147, .105), (98, .16)],
        'clear': [(523, .11), (659, .11), (784, .11), (1046, .36)],
        'over': [(330, .14), (247, .14), (165, .32)],
        'badge': [(988, .08), (1319, .18)],
    }
    for points, pitch in zip((1, 5, 20, 50), (440, 587, 784, 988)):
        cues[points] = [(pitch, .045), (pitch * 1.5, .11)]
    return {name: synth(notes, rate, channels) for name, notes in cues.items()}
