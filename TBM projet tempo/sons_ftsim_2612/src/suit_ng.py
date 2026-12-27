# -*- coding: utf-8 -*-
"""Ng au fil du temps dans les pistes de mise en route et d'arrêt : chemin de meilleure énergie sur un peigne d'ordres (programmation dynamique)."""
import numpy as np
from scipy.signal import stft
from scipy.ndimage import uniform_filter1d
from mesure_pistes import lire
C = 6.25                       # Hz par % de Ng (100 % = 37 500 tr/min)
def suivre(n, ordres, bas, haut, sens, pas=.1, vmax=6., depart=None, fin=None):
    nom, fe, x = lire(n); m = x.mean(1); N = int(.25 * fe); f, t, Z = stft(m, fe, nperseg=N, noverlap=N - int(pas * fe), nfft=4 * N); L = 20 * np.log10(np.abs(Z) + 1e-9)
    G = np.arange(bas, haut, .2); S = np.zeros((len(G), len(t)))
    for o in ordres:
        larg = max(60, .06 * o * C * 30); fond = uniform_filter1d(L, int(larg * 2 / f[1]), axis=0); D = np.clip(L - fond, -2, 20)
        for k in range(len(t)): S[:, k] += np.interp(G * C * o, f, D[:, k])
    if depart: S[np.abs(G - depart) > 1.5, 0] -= 500
    if fin: S[np.abs(G - fin) > 2, -1] -= 500
    K = int(vmax * pas / .2) + 1; V = S[:, 0].copy(); P = np.zeros(S.shape, int); dec = range(-1, K + 1) if sens > 0 else range(-K, 2)
    for k in range(1, len(t)):
        B = np.full((len(dec), len(G)), -1e9)
        for q, d in enumerate(dec):
            if d >= 0: B[q, d:] = V[:len(G) - d]
            else: B[q, :d] = V[-d:]
            B[q] -= .3 * abs(d)
        a = B.argmax(0); P[:, k] = np.array(list(dec))[a]; V = B.max(0) + S[:, k]
    i = int(V.argmax()); R = np.zeros(len(t))
    for k in range(len(t) - 1, -1, -1): R[k] = G[i]; i = max(0, min(len(G) - 1, i - P[i, k]))
    return t, R
if __name__ == "__main__":
    for n, o, b, h, s, d, e in ((1, (1, 2, 3), 1, 20, 1, None, 17), (12, (16, 32, 48), 1, 20, 1, None, 17.8), (3, (1, 2), 14, 60, 1, 16.8, 51.5), (14, (16, 32, 48), 14, 60, 1, 18, 53), (11, (1, 2, 3), 2, 60, -1, 52, None), (20, (16, 32, 48), 2, 60, -1, 53, None)):
        t, R = suivre(n, o, b, h, s, depart=d, fin=e); print("%02d" % n, " ".join("%.0f:%.1f" % (t[k], R[k]) for k in range(0, len(t), 10)))
    for n in (3, 14, 11, 20):
        nom, fe, x = lire(n); q = int(.1 * fe); m = x.mean(1); e = [10 * np.log10((m[i:i + q] ** 2).mean() + 1e-12) for i in range(0, min(len(m), int(3.6 * fe)), q)]; print("%02d niveau par 0,1 s :" % n, " ".join("%.0f" % v for v in e))
