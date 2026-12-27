# -*- coding: utf-8 -*-
"""Troisieme tuile : grain plisse REGULIER partout (rien de grand ni de rare : une tache se repeterait tous les 64 mm et se verrait). Les longs plis de tension restent dans la grande carte."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
O = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/images/"; n, L = 1024, 64.0; px = L / n; rng = np.random.default_rng(962)
def bruit(ech, sx=1.0, sy=1.0, ang=0.0, larg=.45):
    f = np.fft.fftfreq(n, px); fx, fy = np.meshgrid(f, f); c, s = np.cos(ang), np.sin(ang); u, v = (fx * c + fy * s) * sx, (-fx * s + fy * c) * sy; r = np.hypot(u, v); A = np.exp(-((r - 1 / ech) / (larg / ech)) ** 2); z = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * A).real; return z / z.std()
def ride(ech, sx, ang, w): z = bruit(ech, sx, 1.0, np.radians(ang), .3); g = np.hypot(np.roll(z, -1, 0) - np.roll(z, 1, 0), np.roll(z, -1, 1) - np.roll(z, 1, 1)) / (2 * px); g = np.maximum(g, .9 / ech); return np.exp(-(z / g / w) ** 2)
y, x = np.mgrid[:n, :n] * px; X = np.c_[(x + .30 * bruit(2.6)).ravel(), (y + .30 * bruit(2.6)).ravel()] % L; T = np.radians(65); k = int(L / 1.15); a, b = np.mgrid[:k, :k]; P_ = (np.c_[a.ravel(), b.ravel()] + .5 + .85 * (rng.random((k * k, 2)) - .5)) * L / k; d, i = cKDTree(P_, boxsize=L).query(X, k=2); e = np.clip((d[:, 1] - d[:, 0]).reshape(n, n) / .40, 0, 1); cel = (1 - e * e * (3 - 2 * e)) * (.35 + .65 * rng.random(k * k)[i[:, 0]].reshape(n, n))          # sillons de cellules, inegaux
r1, r2 = ride(2.9, .50, 65, .15), ride(2.3, .60, 95, .13); S = np.maximum(np.maximum(.95 * r1, .85 * r2), .80 * cel)
h = -.062 * nd.gaussian_filter(S, .8, mode="wrap") + .010 * bruit(1.6) + .004 * bruit(.6); gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * px); gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px); print("pente efficace %.1f deg ; creux a bosse %.3f mm" % (np.degrees(np.arctan(np.sqrt((gx ** 2 + gy ** 2).mean()))), np.ptp(h)))
N = np.stack([-gx, -gy, np.ones_like(h)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); Image.fromarray(np.clip(N * 127.5 + 128, 0, 255).astype(np.uint8)).save(O + "detail_cuir3_NORM.png")
c = nd.gaussian_filter(S, .8, mode="wrap"); c -= c.mean(); R = np.clip(128 - 24 * c, 0, 255); G = np.clip(128 + 18 * c, 0, 255); Image.fromarray(np.stack([R, G, np.full_like(R, 128)], -1).round().astype(np.uint8)).save(O + "detail_cuir3_COMP.png"); print("ombre", np.percentile(R, (1, 50, 99)).round(0), "rugosite", np.percentile(G, (1, 50, 99)).round(0))
