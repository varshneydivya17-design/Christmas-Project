"""Synthesize a looping bell arrangement of the traditional Christmas carol."""

from array import array
from pathlib import Path
import math
import wave

RATE = 22050
BEAT = .40
TAU = math.tau

# We Wish You a Merry Christmas, in C major.
MELODY = [
    (67, .5), (72, .5), (72, .5), (74, .5), (72, .5), (71, .5),
    (69, 1), (69, .5), (69, .5), (74, .5), (74, .5), (76, .5),
    (74, .5), (72, .5), (71, .5), (67, 1), (67, .5),
    (76, .5), (76, .5), (77, .5), (76, .5), (74, .5), (72, .5),
    (69, .5), (67, .5), (67, .5), (69, .5), (74, .5), (71, .5),
    (72, 1.5),
]
CHORDS = [(48, 55, 60), (55, 59, 62), (45, 52, 57), (55, 59, 62),
          (41, 53, 57), (48, 55, 60), (50, 53, 57), (55, 59, 62),
          (48, 55, 60), (41, 53, 57), (55, 59, 62), (48, 55, 60)]


def add_bell(track, start, note, volume, seconds, mellow=False):
    """Add a softly struck, decaying bell with a few inharmonic overtones."""
    frequency = 440 * 2 ** ((note - 69) / 12)
    partials = [(1, 1, 2.7), (2, .34, 4.2), (3.01, .18, 5.8),
                (4.18, .10, 7.5), (6.07, .04, 9.5)]
    if mellow:
        partials = [(1, 1, 2.2), (2, .25, 3.5), (3, .10, 5)]
    offset = round(start * RATE)
    for i in range(round(seconds * RATE)):
        t = i / RATE
        attack = min(1, t / .008)
        tail = min(1, max(0, (seconds - t) / .12))
        sample = sum(a * math.exp(-decay * t) * math.sin(TAU * frequency * ratio * t)
                     for ratio, a, decay in partials
                     if frequency * ratio < RATE / 2)
        track[(offset + i) % len(track)] += volume * attack * tail * sample


def write_music(path):
    phrase_beats = sum(duration for _, duration in MELODY)
    repeats = 2
    length = round(phrase_beats * BEAT * repeats * RATE)
    track = array("d", [0]) * length
    for repeat in range(repeats):
        beat = repeat * phrase_beats
        for note, duration in MELODY:
            add_bell(track, beat * BEAT, note, .30, min(1.7, duration * BEAT + .72))
            beat += duration
        for bar in range(math.ceil(phrase_beats / 3)):
            chord = CHORDS[bar % len(CHORDS)]
            for beat_in_bar, note in enumerate(chord):
                position = bar * 3 + beat_in_bar
                if position < phrase_beats:
                    start = (repeat * phrase_beats + position) * BEAT
                    add_bell(track, start, note, .085 if beat_in_bar == 0 else .055,
                             .85, mellow=True)
    # A quiet echo adds space to the bells. Wrap it across the loop boundary.
    delay = round(.085 * RATE)
    peak = max(abs(v + .13 * track[(i - delay) % length]) for i, v in enumerate(track))
    scale = 28000 / max(peak, .01)
    samples = array("h", (round((v + .13 * track[(i - delay) % length]) * scale)
                           for i, v in enumerate(track)))
    import sys
    if sys.byteorder != "little":
        samples.byteswap()
    with wave.open(str(path), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(RATE)
        output.writeframes(samples.tobytes())


if __name__ == "__main__":
    write_music(Path(__file__).resolve().parent / "christmas-bells.wav")
    print("Christmas bells are ready.")
