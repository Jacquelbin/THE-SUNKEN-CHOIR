"""Generate the game's sound effects from scratch (no recordings).

Each effect is built from simple waves (sine, square, noise) with a pitch
sweep and a volume envelope, then saved as a mono 16-bit WAV.
Written by Claude (Anthropic) after the course submission.

Run:  python3 sfx_generator_by_claude.py OUTPUT_FOLDER
"""
import os
import sys
import wave
import numpy as np

RATE = 22050
rng = np.random.default_rng(7)


def timeline(seconds):
    return np.arange(int(RATE * seconds)) / RATE


def sweep(start, end, seconds):
    """Phase for a tone gliding from start Hz to end Hz."""
    freq = np.linspace(start, end, int(RATE * seconds))
    return 2 * np.pi * np.cumsum(freq) / RATE


def envelope(n, attack=0.005, curve=4.0):
    t = np.linspace(0, 1, n)
    a = max(1, int(RATE * attack))
    env = np.exp(-curve * t)
    env[:a] *= np.linspace(0, 1, a)
    return env


def lowpass(signal, amount):
    """One-pole smoothing: amount near 1 = darker."""
    out = np.empty_like(signal)
    value = 0.0
    for i, s in enumerate(signal):
        value = amount * value + (1 - amount) * s
        out[i] = value
    return out


def save(folder, name, signal, peak=0.32):
    signal = signal / (np.max(np.abs(signal)) + 1e-9) * peak
    data = (signal * 32767).astype(np.int16)
    with wave.open(os.path.join(folder, name + '.wav'), 'wb') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(data.tobytes())


def noise(seconds):
    return rng.uniform(-1, 1, int(RATE * seconds))


def make(folder):
    # slash: a filtered noise whoosh
    n = noise(0.14)
    save(folder, 'slash', lowpass(n, 0.55) * envelope(len(n), 0.01, 6), 0.22)

    # hit: low thump plus a short bright click
    t = timeline(0.12)
    thump = np.sin(sweep(180, 60, 0.12)) * envelope(len(t), 0.002, 9)
    click = lowpass(noise(0.12), 0.2) * envelope(len(t), 0.001, 40)
    save(folder, 'hit', thump + 0.5 * click, 0.34)

    # jump: a soft rising square blip
    t = timeline(0.12)
    square = np.sign(np.sin(sweep(300, 620, 0.12)))
    save(folder, 'jump', lowpass(square, 0.7) * envelope(len(t), 0.004, 5), 0.16)

    # land: a short low thud
    t = timeline(0.09)
    thud = np.sin(sweep(120, 50, 0.09)) + 0.4 * lowpass(noise(0.09), 0.85)
    save(folder, 'land', thud * envelope(len(t), 0.002, 10), 0.22)

    # dash: a quick airy sweep
    n = noise(0.18)
    whoosh = lowpass(n, 0.35) * np.sin(np.linspace(0, np.pi, len(n)))
    save(folder, 'dash', whoosh, 0.2)

    # hurt: a falling buzzy tone
    t = timeline(0.25)
    buzz = np.sign(np.sin(sweep(420, 110, 0.25)))
    save(folder, 'hurt', lowpass(buzz, 0.6) * envelope(len(t), 0.003, 4), 0.26)

    # enemy dies: a pop and a short noise burst
    t = timeline(0.3)
    pop = np.sin(sweep(500, 90, 0.3)) * envelope(len(t), 0.002, 7)
    burst = lowpass(noise(0.3), 0.6) * envelope(len(t), 0.002, 12)
    save(folder, 'enemy_die', pop + 0.6 * burst, 0.3)

    # lantern: a bell, a few inharmonic partials ringing out
    t = timeline(1.4)
    bell = sum(amp * np.sin(2 * np.pi * f * t) * np.exp(-t * d)
               for f, amp, d in [(660, 1, 2.2), (1320, 0.5, 3.5),
                                 (1980, 0.25, 5), (2770, 0.15, 7)])
    save(folder, 'lantern', bell * envelope(len(t), 0.002, 0.1), 0.24)

    # buy: two bright notes
    parts = []
    for f in (880, 1175):
        t = timeline(0.13)
        parts.append(np.sin(2 * np.pi * f * t) * np.exp(-t * 18))
    save(folder, 'buy', np.concatenate(parts), 0.24)

    # pickup: a rising arpeggio
    parts = []
    for f in (523, 659, 784, 1047):
        t = timeline(0.09)
        parts.append(np.sin(2 * np.pi * f * t) * np.exp(-t * 14))
    save(folder, 'pickup', np.concatenate(parts), 0.24)

    # dart: a short wooden twang
    t = timeline(0.1)
    twang = np.sin(sweep(900, 400, 0.1)) * envelope(len(t), 0.001, 20)
    save(folder, 'dart', twang + 0.3 * lowpass(noise(0.1), 0.3) * envelope(len(t), 0.001, 50), 0.16)

    # parry: a metallic ping when a dart is cut out of the air
    t = timeline(0.3)
    ping = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 14) for f in (1800, 2650))
    save(folder, 'parry', ping, 0.22)

    # crumble: low rumbling gravel
    n = noise(0.45)
    rumble = lowpass(n, 0.92) * envelope(len(n), 0.02, 3)
    save(folder, 'crumble', rumble, 0.3)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'sfx'
    os.makedirs(out, exist_ok=True)
    make(out)
    print('saved to', out)
