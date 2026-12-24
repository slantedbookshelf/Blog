"""Render the original score and practical-sound synthesis for A World Between Pages.

Run with Python, NumPy and SciPy. No external audio, samples or network access.
"""

from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile


OUT = Path(__file__).resolve().parents[1] / "audio"
SR = 48000
N = 60 * SR
TAU = 2 * np.pi
rng = np.random.default_rng(55553)


def timeline(duration):
    return np.arange(round(duration * SR)) / SR


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def level(x):
    return np.sqrt(np.mean(x * x))


def band(x, low, high, order=2):
    sos = signal.butter(order, [low, high], "bandpass", fs=SR, output="sos")
    return signal.sosfilt(sos, x, axis=0)


def noise(t, low, high):
    y = band(rng.normal(size=t.size), low, high)
    return y / level(y)


def wander(t, speed):
    pos = np.arange(0, t[-1] + 2 / speed, 1 / speed)
    return np.interp(t, pos, rng.uniform(-1, 1, len(pos)))


def place(bus, start, y, pan=0.0):
    # Equal-power pan. A vector gives the moving source a continuous path.
    i = round(start * SR)
    view = bus[i:i + len(y)]
    angle = (pan + 1) * np.pi / 4
    view[:, 0] += (y * np.cos(angle))[:len(view)]
    view[:, 1] += (y * np.sin(angle))[:len(view)]


def room(bus, rt, wet, delay):
    """Diffuse stereo reflections with a shorter decay for upper frequencies."""
    t = timeline(rt)
    reverb = np.zeros_like(bus)
    for ear in range(2):
        h = np.zeros_like(t)
        for low, high, tail, gain in [(90, 950, 1, 1), (950, 4600, .70, .69),
                                       (4600, 9600, .44, .27)]:
            h += gain * noise(t, low, high) * np.exp(-6.9 * t / (tail * rt))
        h *= smooth((t - delay) / .036)
        h /= np.linalg.norm(h)
        for tm, gain in [(.006, .39), (.015, -.32), (.029, .26), (.048, .19)]:
            h[round((delay + tm + rng.uniform(-.003, .003)) * SR)] += gain
        side = .68 * bus[:, ear] + .32 * bus[:, 1 - ear]
        reverb[:, ear] = signal.oaconvolve(side, h)[:N]
    return bus + reverb * (wet * level(bus) / level(reverb))


def hz(note):
    pitch = "C C# D D# E F F# G G# A A# B".split().index(note[:-1])
    return 440 * 2 ** ((int(note[-1]) - 4) + (pitch - 9) / 12)


def felt(bus, start, note, vel, pedal):
    """Two slightly detuned sets of stiff-string modes, plus key and damper noise."""
    f = hz(note)
    t = timeline(pedal - start + .78)
    pan = np.clip(.18 * np.log2(f / 294), -.43, .43)
    stiffness = .00012 + .00026 * (f / 630) ** 2
    ring = (245 / f) ** .31
    pitch = f * (1 + .00065 * np.log2(f / 392))
    y = np.zeros_like(t)
    # Unequal modal energy models the response of the bridge and hammer felt.
    modes = [min(1, f / 160), .69, .47, .25, .16, .101, .067, .029, .057,
             .072, .083, .054, .042, .023, .008, .015, .018, .013]
    hammer = np.exp(-t * 15)
    for n, strength in enumerate(modes, 1):
        fn = pitch * n * np.sqrt(1 + stiffness * (n * n - 1))
        if fn > 7800:
            break
        fast = 1.11 * ring / n ** .45
        slow = 2.69 * ring / n ** .32
        amp = strength * (vel ** (.075 * n)) / (1 + (fn / 3250) ** 2)
        phase = TAU * (fn * t + rng.uniform(-.17, .17))
        detune = TAU * (.21 + .00026 * f) * n * t
        y += amp * (.64 * np.exp(-t / fast) + .31 * np.exp(-t / slow) + .08 * n * hammer) * (
            .52 * np.sin(phase) + .31 * np.sin(phase + detune) + .17 * np.sin(phase - 1.26 * detune))
    attack = (1 - np.exp(-t * 310)) * (1 - np.exp(-t * 455))
    damping = np.exp(-np.maximum(t - (pedal - start), 0) * 10)
    y *= attack * damping
    thump = (.152 * noise(t, 70, 310) + .081 * noise(t, 800, 5100)) * np.exp(-t * 62)
    place(bus, start, (y + thump * smooth(t / .003)) * vel * (245 / f) ** .15, pan)
    # Damper touching felt.
    td = timeline(.16)
    place(bus, pedal, .0024 * noise(td, 130, 1850) * np.sin(np.pi * td / .16) ** 3, pan)


# The opening D–E–A–F# figure contracts, turns over and comes home after the fold.
# Each row ends with a pedal lift. The time in each tuple is the actual onset.
PIANO = [
    (6.65, [(.68, "D3", .43), (.78, "A3", .29), (1.08, "D4", .56),
            (2.19, "E4", .38), (3.82, "A4", .56), (4.94, "F#4", .45)]),
    (12.94, [(6.72, "B2", .44), (6.79, "F#3", .29), (7.88, "D4", .48),
             (9.40, "E4", .41), (10.18, "F#4", .52), (11.82, "A4", .43)]),
    (16.82, [(13.08, "G2", .46), (13.19, "D3", .29), (13.76, "B3", .37),
             (14.98, "D4", .45), (16.03, "A4", .54)]),
    (19.98, [(16.91, "A2", .42), (17.09, "E3", .31), (17.52, "E4", .44),
             (18.34, "B4", .51), (19.02, "A4", .33)]),
    (24.26, [(20.11, "C3", .63), (20.18, "G3", .48), (20.29, "B3", .41),
             (20.43, "E4", .55), (20.56, "G4", .59), (21.68, "F#4", .42),
             (22.74, "D5", .56), (23.88, "B4", .47)]),
    (28.09, [(24.32, "G2", .48), (24.39, "D3", .39), (24.87, "A3", .33),
             (25.31, "B3", .33), (26.02, "A4", .45), (26.77, "G4", .34)]),
    (32.14, [(28.19, "B2", .46), (28.29, "F#3", .31), (28.38, "D4", .43),
             (29.49, "E4", .35), (30.47, "A4", .48), (31.43, "F#4", .39)]),
    (36.04, [(32.21, "C#3", .42), (32.36, "A3", .34), (32.91, "E4", .45),
             (33.46, "A4", .48), (34.57, "B4", .43), (35.41, "E5", .33)]),
    (39.94, [(36.09, "D3", .55), (36.18, "A3", .39), (36.37, "F#4", .48),
             (37.13, "A4", .43), (38.03, "C#5", .47), (38.95, "E5", .57),
             (39.52, "C#5", .33)]),
    (43.97, [(40.02, "E3", .51), (40.20, "B3", .37), (40.47, "G4", .48),
             (41.06, "B4", .43), (42.01, "D5", .53), (42.57, "F#5", .59),
             (43.37, "E5", .38)]),
    (47.85, [(44.07, "G2", .58), (44.18, "D3", .38), (44.44, "B3", .35),
             (44.90, "D4", .48), (45.34, "A4", .52), (46.03, "B4", .54),
             (46.63, "D5", .58), (47.37, "A5", .49)]),
    (51.55, [(47.98, "A2", .63), (48.09, "E3", .49), (48.24, "D4", .47),
             (48.36, "E4", .55), (48.47, "B4", .59), (48.61, "E5", .56),
             (49.63, "D5", .48), (50.49, "C#5", .43)]),
    (58.37, [(52.24, "D3", .52), (52.32, "A3", .37), (52.57, "D4", .47),
             (53.60, "E4", .39), (54.74, "A4", .52), (55.89, "F#4", .44),
             (56.13, "D5", .28)]),
]


def bow(bus, start, end, note, vol, pan):
    """A desk of three softly bowed instruments with independent pitch drift."""
    t = timeline(end - start)
    f = hz(note)
    swell = smooth(t / min(1.75, .37 * t[-1])) * smooth((t[-1] - t) / 1.43)
    for player in range(3):
        phase = rng.uniform(0, TAU)
        vibrato = np.sin(TAU * rng.uniform(4.4, 5.5) * t + phase + .94 * wander(t, 2))
        offset = (player - 1) * .0014 + .0012 * wander(t, 3) + .0024 * vibrato
        cycle = TAU * f * np.cumsum(1 + offset) / SR
        y = np.zeros_like(t)
        for n, amp in enumerate([1, .66, .44, .31, .19, .17, .116, .083, .06, .042,
                                 .031, .028, .019, .014], 1):
            y += amp * np.sin(n * cycle + rng.uniform(0, TAU))
        y += .052 * noise(t, 850, 5200)
        y *= swell * (1 + .12 * wander(t, 3) + .048 * vibrato) * vol / np.sqrt(3)
        place(bus, start + rng.uniform(0, .19), y, pan + .22 * (player - 1))


def render_music():
    keys = np.zeros((N, 2))
    for pedal, chord in PIANO:
        for onset, note, velocity in chord:
            felt(keys, onset, note, velocity, pedal)
    # Broad resonances from the wooden soundboard, woken by different registers.
    body = np.zeros_like(keys)
    for freq, weight in [(102, .33), (154, .32), (233, .27), (290, .26), (488, .25),
                         (769, .21), (1260, .28), (2330, .15)]:
        b, a = signal.iirpeak(freq, 3.6, fs=SR)
        body += weight * signal.lfilter(b, a, keys, axis=0)
    keys = room(band(keys + body, 44, 6100), 3.1, .57, .027)
    strings = np.zeros_like(keys)
    # Interlocking, held common tones. Keep the voice in the centre.
    for start, end, vel, low, mid, high in [
        (3.4, 7.9, .22, "D3", "A3", None),
        (6.12, 14.1, .32, "B2", "F#3", None),
        (11.88, 18.1, .38, "G2", "B3", "D4"),
        (15.82, 20.86, .53, "A2", "E3", "B3"),
        (18.81, 25.15, .73, "C3", "G3", "E4"),
        (23.19, 29.0, .53, "G2", "B3", "D4"),
        (27.22, 33.09, .26, "B2", "F#3", None),
        (30.98, 37.15, .41, "C#3", "E3", "A3"),
        (34.89, 41.18, .56, "D3", "A3", "F#4"),
        (38.69, 45.16, .67, "E3", "B3", "G4"),
        (42.66, 49.1, .78, "G2", "D3", "B3"),
        (46.79, 52.04, .91, "A2", "E3", "A3"),
        (51.21, 58.9, .36, "D3", "A3", "F#4"),
    ]:
        bow(strings, start, end, low, vel, .29)
        bow(strings, start, end, mid, vel * .60, -.35)
        if high:
            bow(strings, start, end, high, vel * .36, -.13)
    strings = room(band(strings, 48, 3400), 3.65, .91, .039)
    return keys + strings * (.62 * level(keys) / level(strings))


def wood(bus, start, vol, pan, pitch=1.0):
    t = timeline(.48)
    y = .61 * noise(t, 110, 1350) * np.exp(-58 * t)
    for f, a, decay in [(92, .49, 12), (147, .6, 21), (236, .37, 38), (419, .22, 54)]:
        y += a * np.sin(TAU * pitch * f * t) * np.exp(-decay * t)
    place(bus, start, y * vol * smooth(t / .0026), pan)


def rustle(bus, start, length, vol, a, b, crisp=1.0):
    t = timeline(length)
    x = t / length
    # A rolling wave of air followed by the stiffer, brighter trailing edge.
    edge = np.sin(np.pi * x ** 1.4) ** 1.6
    body = np.sin(np.pi * x ** .81) ** 2.4
    y = .41 * body * noise(t, 160, 740) + .15 * edge * noise(t, 1350, 4900)
    y += crisp * .118 * edge * noise(t, 5100, 10800)
    y *= 1 + .27 * wander(t, 70) + .36 * wander(t, 16)
    y += .28 * body * noise(t, 100, 300)
    # A few short, irregular clicks from the paper edge.
    for _ in range(int(length * 28 * crisp)):
        i = rng.integers(0, len(y) - 210)
        y[i:i + 210] += edge[i] * .41 * noise(t[:210], 1450, 6800) * np.hanning(210)
    place(bus, start, y * vol, a + (b - a) * smooth(x))


def render_foley():
    bus = np.zeros((N, 2))
    t = timeline(60)
    world = smooth((t - 17) / 4) * smooth((29 - t) / 3)
    lift = smooth((t - 34) / 9) * smooth((52 - t) / 3)
    for side in (-.78, .78):
        air = (.010 + .026 * world + .016 * lift) * noise(t, 85, 470)
        air += (.0024 + .0032 * world) * noise(t, 720, 2600)
        place(bus, 0, air * (.94 + .18 * wander(t, 1.55)), side)
    place(bus, 0, .015 * noise(t, 48, 180) * (1 + .14 * wander(t, .5)), 0)
    # A hand shifts the book, then the binding slides against its neighbours.
    rustle(bus, 6.88, .77, .055, -.52, -.31, .26)
    wood(bus, 7.57, .12, -.3, 1.4)
    rustle(bus, 8.01, 1.59, .11, -.35, .08, .31)
    rustle(bus, 10.74, .51, .067, .15, .22)
    wood(bus, 12.79, .26, .14)
    # Two distinct page turns before paper fills the frame.
    for start, length, vol in [(14.36, .94, .14), (16.61, .81, .15)]:
        rustle(bus, start, length, vol, .49, -.46)
    rustle(bus, 18.5, 1.9, .10, .76, -.68, .38)
    for time, dur, vol, reverse in [(18.19, 4.6, .058, 1), (23.61, 3.78, .034, -1),
                                    (34.38, 4.3, .03, -1), (47.25, 5.18, .058, 1)]:
        u = timeline(dur) / dur
        air = noise(u, 60, 350) * np.sin(np.pi * u) ** 2
        place(bus, time, vol * air, reverse * (1.66 * smooth(u) - .83))
    # Alternating hands and a pencil touching walnut.
    rustle(bus, 27.37, .51, .081, -.52, -.13)
    wood(bus, 27.79, .084, -.13, 2.61)
    for time, a, b in [(30.69, .49, .14), (33.69, -.57, .30)]:
        rustle(bus, time, .59, .113, a, b, .38)
        wood(bus, time + .48, .041, b, 2.25)
    for j, tm in enumerate([32.61, 32.725, 32.823, 32.891, 32.94]):
        wood(bus, tm, .065 * .81 ** j, .37 - .07 * j, 3.55)
    # Passing cards become progressively closer as the bookcase reforms.
    for j, tm in enumerate([36.38, 37.66, 39.19, 41.02, 42.41, 45.63, 46.29, 46.94,
                            47.53, 48.04, 48.61, 49.16, 49.67, 50.12, 50.44]):
        a = (-1) ** j * rng.uniform(.43, .86)
        rustle(bus, tm, max(.36, 1.43 - j * .08), .038 + .004 * j, a, -.53 * a, .71)
    wood(bus, 50.79, .19, -.09, .95)
    rustle(bus, 51.56, 1.34, .102, -.38, .18, .68)
    wood(bus, 52.74, .25, .09, 1.05)
    rustle(bus, 52.72, .31, .053, .11, .24, .3)
    return room(band(bus, 42, 12300), 1.08, .34, .011)


def save(name, bus, rms_db):
    t = timeline(60)
    bus *= (smooth(t / .69) * smooth((60 - t) / 2.33))[:, None]
    bus *= 10 ** (rms_db / 20) / level(bus)
    peak = 20 * np.log10(np.max(np.abs(bus)))
    print(f"{name}   RMS {rms_db:.1f} dBFS   peak {peak:.1f} dBFS", flush=True)
    if peak > -.5:
        raise ValueError("Insufficient peak headroom")
    bus += (rng.random(bus.shape) - rng.random(bus.shape)) / 32768
    wavfile.write(OUT / f"{name}.wav", SR, np.rint(bus * 32767).astype("<i2"))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    save("score", render_music(), -25)
    save("foley", render_foley(), -36.5)
