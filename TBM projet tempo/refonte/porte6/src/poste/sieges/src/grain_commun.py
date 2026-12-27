# -*- coding: utf-8 -*-
"""grain_commun.py : le grain de cuir commun de la refonte (meme formule que refonte/commun/details.py, cuir()), calcule sur 512 mm au lieu de 128 pour ne jamais se repeter sur un siege. Ecrit travail/grain.npz : S (sillons, 0 a 1), h (mm), 6 pixels par mm."""
import numpy as np, time
from scipy import ndimage as nd
from scipy.spatial import cKDTree
T = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/travail/"; L, N = 512.0, 3072


def calcule():
    px = L / N; f = np.fft.fftfreq(N, px).astype(np.float32); fx, fy = np.meshgrid(f, f); rng = np.random.default_rng(964); a = ((np.arange(N) + .5) * px).astype(np.float32); X, Y = np.meshgrid(a, a)
    def br(ech, sx=1.0, sy=1.0, ang=0.0, larg=.45): q, s = np.cos(ang), np.sin(ang); r = np.hypot((fx * q + fy * s) * sx, (-fx * s + fy * q) * sy); z = np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N)).astype(np.float32)) * np.exp(-((r - 1 / ech) / (larg / ech)) ** 2)).real; return (z / z.std()).astype(np.float32)
    def ride(ech, sx, ang, w): z = br(ech, sx, 1.0, np.radians(ang), .3); g = np.hypot(np.roll(z, -1, 0) - np.roll(z, 1, 0), np.roll(z, -1, 1) - np.roll(z, 1, 1)) / (2 * px); return np.exp(-(z / np.maximum(g, .9 / ech) / w) ** 2)
    m = int(round(L / 1.75)); p = L / m; r = np.random.default_rng(11500); i, j = np.meshgrid(np.arange(m), np.arange(m)); C = np.stack([(i.ravel() + .5 + .5 * (j.ravel() % 2) + .85 * (r.random(m * m) - .5)) * p, (j.ravel() + .5 + .85 * (r.random(m * m) - .5)) * p], 1) % L
    P = np.stack([(X + .35 * br(5.6)).ravel() % L, (Y + .35 * br(5.6)).ravel() % L], 1); P[P >= L] = 0; d, q = cKDTree(C, boxsize=L).query(P, 2, workers=4); b = ((d[:, 1] - d[:, 0]) / 2).reshape(N, N); e = np.clip(2 * b / .62, 0, 1); cel = (1 - e * e * (3 - 2 * e)) * (.55 + .45 * np.random.default_rng(5).random(m * m)[q[:, 0]].reshape(N, N)); S = np.maximum(np.maximum(.95 * ride(3.7, .50, 65, .30), .85 * ride(3.1, .60, 95, .27)), .90 * cel); S = nd.gaussian_filter(S, .125 / px, mode="wrap").astype(np.float32); h = (-.24 * S + .012 * br(1.7) + .004 * br(.6)).astype(np.float32); return S, h


if __name__ == "__main__":
    t = time.time(); S, h = calcule(); np.savez(T + "grain.npz", S=S.astype(np.float16), h=h); g = np.gradient(h, L / N); print("pente efficace %.1f deg, sillons %.2f, %.0f s" % (np.degrees(np.arctan(np.sqrt((g[0] ** 2 + g[1] ** 2).mean()))), S.mean(), time.time() - t))
