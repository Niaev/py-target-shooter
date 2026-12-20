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
