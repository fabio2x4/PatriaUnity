"""The wind over L6's loma (Fabio, 2026-12-06: "Wind sound"), made here from noise, so it is ours with no licence to ship: a low roar
of air with gusts rising and falling and a thin whistle in the strongest, 16 s that loop with no seam. Writes Content/Audio/Wind.wav.
Run: py tools/audio/wind.py
"""
import os
import wave

import numpy as np

RATE, SECONDS = 22050, 16
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'PMGuanabo2x4', 'Content', 'Audio', 'Wind.wav')


def band(noise, lo, hi):
    """Noise kept between lo and hi Hz, by its spectrum: periodic, so the loop has no seam."""
    f = np.fft.rfft(noise)
    hz = np.fft.rfftfreq(len(noise), 1 / RATE)
    f[(hz < lo) | (hz > hi)] = 0
    return np.fft.irfft(f, len(noise))


def loop_curve(rnd, n, knots):
    """A slow curve 0..1 through random knots that comes back to where it began."""
    k = rnd.uniform(0, 1, knots)
    k = np.append(k, k[0])
    x = np.linspace(0, knots, n, endpoint=False)
    i = np.floor(x).astype(int)
    t = x - i
    t = t * t * (3 - 2 * t)
    return k[i] * (1 - t) + k[i + 1] * t


def main():
    rnd = np.random.default_rng(18950418)
    n = RATE * SECONDS
    gust = loop_curve(rnd, n, 7) ** 1.5
    body = band(rnd.normal(size=n), 60, 700)
    body /= np.abs(body).max()
    hiss = band(rnd.normal(size=n), 900, 2600)
    hiss /= np.abs(hiss).max()
    #--- The whistle: a narrow band whose pitch wanders with the gust.
    whistle = band(rnd.normal(size=n), 1150, 1300) * loop_curve(rnd, n, 11)
    whistle /= np.abs(whistle).max()
    sound = body * (0.35 + 0.65 * gust) + hiss * 0.25 * gust + whistle * 0.12 * np.clip(gust - 0.45, 0, 1) * 2
    sound = sound / np.abs(sound).max() * 0.8
    pcm = np.round(sound * 32767).astype('<i2')
    with wave.open(OUT, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm.tobytes())
    print('wrote', os.path.normpath(OUT), f'{SECONDS}s')


if __name__ == '__main__':
    main()
