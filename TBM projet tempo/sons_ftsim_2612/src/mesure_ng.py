# -*- coding: utf-8 -*-
"""Générateur de gaz : raies fines par ordre (16, 32, 48, 64 fois Ng) et parenté des pistes 10 et 19."""
import numpy as np
from scipy.signal import stft, resample_poly
from mesure_pistes import lire
C = 625.0      # 100 % Ng = 37 500 tr/min = 625 Hz, famille PT6A
def ng(m, fe, bas, haut, ordres=(16, 32, 48, 64)):
    f, t, Z = stft(m, fe, nperseg=int(.5 * fe), noverlap=int(.25 * fe), nfft=4 * int(.5 * fe)); L = 20 * np.log10(np.abs(Z) + 1e-10); g = np.arange(bas, haut, .1); R = []
    for i in range(L.shape[1]):
        from scipy.ndimage import uniform_filter1d
        D = L[:, i] - uniform_filter1d(L[:, i], int(200 / f[1])); s = sum(np.clip(np.interp(g / 100 * C * o, f, D), -3, 25) for o in ordres if o * haut * C / 100 < fe / 2 * .95); a = np.argmax(s); R.append((t[i], g[a], s[a]))
    return R
for n, b, h in ((1, 3, 25), (2, 10, 25), (12, 3, 30), (13, 10, 25), (3, 8, 70), (14, 8, 70), (4, 35, 95), (5, 35, 95), (15, 35, 95), (16, 35, 95), (7, 45, 105), (17, 45, 105), (9, 45, 105), (18, 45, 105), (8, 45, 105), (6, 10, 105), (10, 45, 105), (19, 45, 105), (11, 3, 70), (20, 3, 70)):
    nom, fe, x = lire(n); R = ng(x.mean(1), fe, b, h); p = max(1, len(R) // 12); print("%02d" % n, " ".join("%.0f:%.1f(%d)" % q for q in R[::p]))
e = []
for n in (10, 19):
    nom, fe, x = lire(n); m = x.mean(1); q = int(.05 * fe); e.append(np.array([np.log((m[i:i + q] ** 2).mean()) for i in range(0, len(m) - q, q)]))
a, b = [v - v.mean() for v in e]; from scipy.signal import resample
best = max((float(np.corrcoef(resample(a, k)[max(0, -d):][:200], b[max(0, d):][:200])[0, 1]), k, d) for k in range(len(a) - 14, len(a) + 15) for d in range(-10, 11)); print("enveloppes 10 / 19 : corr %.2f, longueur %d -> %d (rapport %.3f), decalage %d" % (best[0], len(a), best[1], best[1] / len(a), best[2]), "durees", len(a), len(b))
