"""Writes Content/Audio/Roar.wav, a waterfall's roar to loop: noise shaped here, so it carries no licence.

Deep rumble (white noise integrated, leaking), a broad wash over it and a little hiss of spray, each swelling on
its own slow cycle. Six seconds that loop without a seam: the last half second is faded into the first.
Mono 16-bit at 22050 Hz like the other effects. Seeded, so a rerun writes the same file.
"""
import math, random, struct, wave

RATE = 22050
SECONDS = 6.0
SEAM = 0.5
OUT = 'C:/Users/Fabio/source/repos/pmguanabo2x4/PMGuanabo2x4/Content/Audio/Roar.wav'


def main():
    rnd = random.Random(1895)
    n = int(RATE * (SECONDS + SEAM))
    brown = lp = hp_in = hp_out = 0.0
    raw = []
    for i in range(n):
        t = i / RATE
        x = rnd.uniform(-1.0, 1.0)
        brown = (brown + 0.02 * x) * 0.995
        lp += 0.12 * (x - lp)
        hp = 0.7 * (hp_out + x - hp_in)
        hp_in, hp_out = x, hp
        # Cycles that fit the loop a whole number of times, so the seam does not jump.
        a = 1.0 + 0.18 * math.sin(2 * math.pi * t * 2 / SECONDS)
        b = 1.0 + 0.25 * math.sin(2 * math.pi * t * 5 / SECONDS + 1.3)
        c = 1.0 + 0.35 * math.sin(2 * math.pi * t * 9 / SECONDS + 0.4)
        raw.append(brown * 9.0 * a + lp * 0.9 * b + hp * 0.12 * c)
    body = int(RATE * SECONDS)
    seam = int(RATE * SEAM)
    out = raw[:body]
    for i in range(seam):
        k = i / seam
        out[i] = out[i] * k + raw[body + i] * (1.0 - k)
    peak = max(abs(v) for v in out)
    w = wave.open(OUT, 'wb')
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(RATE)
    w.writeframes(b''.join(struct.pack('<h', int(v / peak * 0.6 * 32767)) for v in out))
    w.close()
    print(OUT, body, 'frames')


main()
