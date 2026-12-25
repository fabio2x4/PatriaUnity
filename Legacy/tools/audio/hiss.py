"""Writes Content/Audio/Hiss.wav, the majá's hiss: white noise shaped to a snake's breath out, made here so it carries no licence.

Two bands of noise (a sharp high one, a softer one under it) with a quick swell and a long falling tail, mono 16-bit at
22050 Hz like the other effects. Seeded, so a rerun writes the same file.
"""
import math, random, struct, wave

RATE = 22050
SECONDS = 0.95
OUT = 'C:/Users/Fabio/source/repos/pmguanabo2x4/PMGuanabo2x4/Content/Audio/Hiss.wav'


def main():
    rnd = random.Random(1895)
    n = int(RATE * SECONDS)
    # One-pole filters: a high-pass for the hiss, a low-pass under it for body.
    hp_prev_in = hp_prev_out = lp = 0.0
    a_hp = 0.80
    a_lp = 0.25
    out = []
    for i in range(n):
        t = i / RATE
        x = rnd.uniform(-1.0, 1.0)
        hp = a_hp * (hp_prev_out + x - hp_prev_in)
        hp_prev_in, hp_prev_out = x, hp
        lp += a_lp * (x - lp)
        swell = min(1.0, t / 0.06)
        fall = math.exp(-max(0.0, t - 0.18) * 3.2)
        flutter = 1.0 + 0.12 * math.sin(2 * math.pi * 23 * t)
        out.append((0.75 * hp + 0.3 * lp) * swell * fall * flutter)
    peak = max(abs(v) for v in out)
    w = wave.open(OUT, 'wb')
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(RATE)
    w.writeframes(b''.join(struct.pack('<h', int(v / peak * 0.7 * 32767)) for v in out))
    w.close()
    print(OUT, n, 'frames')


main()
