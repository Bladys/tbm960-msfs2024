# cherche_son.py motif.wav enregistrement.wav ... : le motif est-il dans l'enregistrement ? (correlation, pic / bruit)
import sys, wave, numpy as np
from scipy.signal import resample_poly, fftconvolve, butter, sosfiltfilt
from math import gcd
def lit(p, voie=None):
    w = wave.open(p); n, c, sr, larg = w.getnframes(), w.getnchannels(), w.getframerate(), w.getsampwidth(); b = w.readframes(n)
    x = (np.frombuffer(b, np.int16) / 32768. if larg == 2 else np.frombuffer(b, np.float32).astype(float) if larg == 4 else None).reshape(-1, c); x = x.mean(1)
    if sr != 22050: g = gcd(sr, 22050); x = resample_poly(x, 22050 // g, sr // g)
    return x
sos = butter(4, [150, 8000], 'band', fs=22050, output='sos')
def blanc(x):   # spectre aplati : chaque bande compte autant
    X = np.fft.rfft(x); A = np.abs(X); k = 401; m = np.convolve(A, np.ones(k) / k, 'same') + 1e-9; return np.fft.irfft(X / m, len(x))
import os
m = lit(sys.argv[1]); m = m[: int(22050 * 5)]; m = blanc(sosfiltfilt(sos, m)); m /= np.sqrt((m ** 2).sum()); n = len(m)
for f in sys.argv[2:]:
    if not os.path.exists(f): print(f, 'absent'); continue
    x = blanc(sosfiltfilt(sos, lit(f))); E = np.concatenate([[0], np.cumsum(x ** 2)]); E = E[n:] - E[:-n]; E = np.maximum(E, np.median(E) * .02)
    c = np.abs(fftconvolve(x, m[::-1], 'valid')) / np.sqrt(E); s = np.median(c) / .6745; L = []
    d = c.copy()
    for _ in range(4): k = int(d.argmax()); L.append('%.2f s (%.0f fois, %.3f)' % (k / 22050, d[k] / s, d[k])); d[max(0, k - 4000): k + 4000] = 0
    print('%-44s %s' % (f[-44:], ' ; '.join(L)))
