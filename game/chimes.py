"""Original bell phrases and boot sounds for the active Pygame mixer."""
from array import array
from functools import lru_cache
from math import exp, sin, tau
from random import Random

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


def _boot(foot,rate,channels):
    """A soft heel impact followed by a short, filtered scuff."""
    rng = Random(42+foot)
    repeat = max(1,round(rate/11025))
    pcm = array("h")
    noise = 0
    for i in range(round(.09*rate/repeat)):
        t = i*repeat/rate
        noise = .6*noise+.4*rng.uniform(-1,1)
        thump = sin(tau*t*(120+foot*6-430*t))*exp(-57*t)
        scuff = noise*exp(-48*abs(t-.019))
        envelope = min(1,t*500,max(0,(.09-t)*100))
        pcm.extend([round(envelope*(1200*thump+850*scuff))]*(channels*repeat))
    return pg.mixer.Sound(buffer=pcm)


class Chimes:
    def __init__(self):
        self.enabled = True
        self.volume = 1.0
        self.steps = {}

    def step(self,foot):
        mixer = pg.mixer.get_init()
        if self.enabled and self.volume and mixer and mixer[1]==-16:
            if foot not in self.steps:
                self.steps[foot] = _boot(foot,mixer[0],mixer[2])
            sound = self.steps[foot]
            sound.set_volume(self.volume)
            sound.play()

    def play(self,*notes):
        mixer = pg.mixer.get_init()
        if self.enabled and self.volume and mixer and mixer[1]==-16:
            sound = phrase(notes,mixer[0],mixer[2])
            sound.set_volume(self.volume)
            sound.play()

