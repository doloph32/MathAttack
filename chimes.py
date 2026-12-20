"""Small original bell phrases synthesised for the active Pygame mixer."""
from array import array
from functools import lru_cache
from math import exp, sin, tau

import pygame as pg


@lru_cache(maxsize=16)
def phrase(notes, rate, channels):
    step = int(.105 * rate)
    length = int(.53 * rate)
    data = array("h", [0]) * (channels*(length + (len(notes)-1)*step))
    for beat,note in enumerate(notes):
        frequency = 440 * 2**((note-69)/12)
        for j in range(length):
            t = j/rate
            a = tau*t*frequency
            env = min(1,t*120) * exp(-8*t) * (1-j/length)
            sample = round(3200 * env * (sin(a)+.24*sin(2.01*a)+.1*sin(3*a)))
            for ch in range(channels):
                data[(beat*step+j)*channels+ch] += sample
    return pg.mixer.Sound(buffer=data)


class Chimes:
    def __init__(self):
        self.enabled = True
        self.volume = 1.0

    def play(self,*notes):
        mixer = pg.mixer.get_init()
        if self.enabled and self.volume and mixer and mixer[1]==-16:
            sound = phrase(notes,mixer[0],mixer[2])
            sound.set_volume(self.volume)
            sound.play()

