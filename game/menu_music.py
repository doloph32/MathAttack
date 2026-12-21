"""Briarbell's title music. Quiet plucked strings and a pipe in 6/8."""
from array import array
from math import exp, sin, tau

import pygame as pg


# Each bar contains a broken chord and a pipe melody in MIDI pitches.
# A zero in the melody leaves space for the previous note to ring.
_SCORE = (
    ((50, 57, 65), (0, 0, 0, 69, 0, 72)),
    ((46, 53, 62), (74, 0, 0, 70, 0, 69)),
    ((48, 55, 64), (67, 0, 64, 67, 0, 69)),
    ((50, 57, 65), (65, 0, 0, 0, 0, 0)),
    ((43, 50, 58), (62, 0, 65, 67, 0, 0)),
    ((46, 53, 62), (70, 0, 69, 65, 0, 62)),
    ((48, 55, 64), (64, 0, 67, 72, 0, 70)),
    ((45, 52, 60), (69, 0, 0, 0, 0, 0)),
    ((53, 60, 69), (72, 0, 69, 65, 0, 69)),
    ((48, 55, 64), (67, 0, 0, 64, 0, 67)),
    ((50, 57, 65), (69, 0, 72, 74, 0, 0)),
    ((46, 53, 62), (70, 0, 0, 0, 0, 0)),
    ((43, 50, 58), (67, 0, 70, 74, 0, 70)),
    ((45, 52, 60), (69, 0, 67, 64, 0, 0)),
    ((50, 57, 65), (65, 0, 64, 62, 0, 0)),
    ((50, 57, 65), (0, 0, 0, 0, 0, 0)),
)
_ARPEGGIO = (0, 1, 2, 1, 2, None)
_STEP_MS = 285


def _note(pitch, pipe):
    """Generate PCM directly, without file decoders or optional audio modules."""
    rate,_,channels = pg.mixer.get_init()
    # Keep synthesis near 11 kHz even when the output device uses 44/48 kHz.
    repeat = max(1,round(rate/11025))
    rate /= repeat
    frequency = 440 * 2**((pitch-69)/12)
    duration = .45 if pipe else .88
    pcm = array("h")
    for sample in range(round(rate * duration)):
        t = sample / rate
        a = tau * frequency * t
        if pipe:
            a += .10 * sin(tau * 4.8 * t)
            tone = sin(a) + .12*sin(2*a) + .045*sin(3*a)
            envelope = 2250 * min(1, t/.045) * min(1, (duration-t)/.27)
        else:
            tone = sin(a) + .39*sin(2*a) + .15*sin(3*a) + .08*sin(4*a)
            envelope = 2750 * min(1, t/.007) * exp(-5*t) * (1-t/duration)
        pcm.append(round(tone * envelope))

    stride = channels * repeat
    output = array("h",[0]) * (len(pcm)*stride)
    for offset in range(stride):
        output[offset::stride] = pcm
    return pg.mixer.Sound(buffer=output)


class MenuMusic:
    def __init__(self):
        self.sounds = {}
        self.volume = 0
        self.pulse = 0
        self.next_tick = 0

    def _play(self, pitch, pipe=False):
        channel = pg.mixer.find_channel()
        if channel is None:
            return
        key = pitch, pipe
        if key not in self.sounds:
            self.sounds[key] = _note(pitch, pipe)
            self.sounds[key].set_volume(self.volume)
        channel.play(self.sounds[key])

    def update(self, volume):
        """Advance one menu frame with a normalized volume from 0 to 1."""
        mixer = pg.mixer.get_init()
        if not mixer or mixer[1]!=-16:
            self.sounds.clear()
            self.pulse = self.next_tick = self.volume = 0
            return
        volume = max(0., min(1., volume))
        if not volume:
            if self.volume:
                self.stop()
            return
        if self.volume != volume:
            self.volume = volume
            for sound in self.sounds.values():
                sound.set_volume(volume)

        now = pg.time.get_ticks()
        if now < self.next_tick:
            return
        bar, beat = divmod(self.pulse, 6)
        chord, melody = _SCORE[bar]
        string = _ARPEGGIO[beat]
        if string is not None:
            self._play(chord[string])
        if melody[beat]:
            self._play(melody[beat], pipe=True)
        self.pulse = (self.pulse+1) % (len(_SCORE)*6)
        # Keep the beat across variable frame rates. After a long pause
        # resume from here without playing a burst of overdue notes.
        if not self.next_tick or now-self.next_tick >= _STEP_MS:
            self.next_tick = now
        self.next_tick += _STEP_MS

    def stop(self):
        if pg.mixer.get_init():
            for sound in self.sounds.values():
                sound.stop()
        self.pulse = self.next_tick = self.volume = 0

