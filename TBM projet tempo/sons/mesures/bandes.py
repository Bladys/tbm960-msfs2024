# -*- coding: utf-8 -*-
"""Sonie (LUFS) et niveaux par tiers d'octave, aux memes frequences que les mesures des films.
usage : bandes.py a.wav b.wav ..."""
import sys, os, wave, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from scipy.signal import lfilter
C = [22 * 2 ** ((k + 2) / 12) for k in range(0, 115, 4)]


def lire(f):
    w = wave.open(f); n = w.getnframes(); sr = w.getframerate(); ch = w.getnchannels(); sw = w.getsampwidth()
    return sr, (np.frombuffer(w.readframes(n), dtype={2: np.int16, 4: np.int32}[sw]).astype(float) / 2 ** (8 * sw - 1)).reshape(-1, ch)


def pond_k(x, fe):
    f0, G, Q = 1681.974450955533, 3.999843853973347, 0.7071752369554196
    K = np.tan(np.pi * f0 / fe); Vh = 10 ** (G / 20); Vb = Vh ** 0.4996667741545416; a0 = 1 + K / Q + K * K
    x = lfilter([(Vh + Vb * K / Q + K * K) / a0, 2 * (K * K - Vh) / a0, (Vh - Vb * K / Q + K * K) / a0], [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0], x, axis=0)
    f0, Q = 38.13547087602444, 0.5003270373238773; K = np.tan(np.pi * f0 / fe); a0 = 1 + K / Q + K * K
    return lfilter([1, -2, 1], [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0], x, axis=0)


def lufs(x, fe):
    y = pond_k(x, fe); return -0.691 + 10 * np.log10(np.sum(np.mean(y[int(.2 * fe):] ** 2, axis=0)) + 1e-20)


def tiers(x, fe):
    N = len(x); fen = np.hanning(N)[:, None]; P = np.sum(np.abs(np.fft.rfft(x * fen, axis=0)) ** 2, 1) / (np.sum(fen ** 2) * N / 2) / x.shape[1]
    f = np.fft.rfftfreq(N, 1 / fe); return [10 * np.log10(np.sum(P[(f >= c / 2 ** (1 / 6)) & (f < c * 2 ** (1 / 6))]) + 1e-13) for c in C]


if __name__ == "__main__":
    print("%-26s %6s %6s | " % ("Hz", "RMS", "LUFS") + " ".join("%4d" % round(c) for c in C))
    for f in sys.argv[1:]:
        fe, x = lire(f); print("%-26s %6.1f %6.1f | " % (os.path.basename(f)[:26], 10 * np.log10(np.mean(x ** 2) + 1e-20), lufs(x, fe)) + " ".join("%4.0f" % b for b in tiers(x, fe)))
