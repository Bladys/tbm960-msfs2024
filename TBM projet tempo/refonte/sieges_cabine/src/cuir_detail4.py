# -*- coding: utf-8 -*-
"""Quatrieme tuile : 1024 px pour 128 mm (8 px/mm). Sillons larges de 0,5 a 0,7 mm tous les 1,5 a 2 mm : ils survivent a la reduction que fait le jeu a 0,9 m (2 px/mm). Usage : cuir_detail4.py [creux en mm]"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
O = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/images/"; n, L = 1024, 128.0; px = L / n; rng = np.random.default_rng(964); Z = float(sys.argv[1]) if len(sys.argv) > 1 else .16
def bruit(ech, sx=1.0, sy=1.0, ang=0.0, larg=.45):
    f = np.fft.fftfreq(n, px); fx, fy = np.meshgrid(f, f); c, s = np.cos(ang), np.sin(ang); u, v = (fx * c + fy * s) * sx, (-fx * s + fy * c) * sy; r = np.hypot(u, v); A = np.exp(-((r - 1 / ech) / (larg / ech)) ** 2); z = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * A).real; return z / z.std()
def ride(ech, sx, ang, w): z = bruit(ech, sx, 1.0, np.radians(ang), .3); g = np.hypot(np.roll(z, -1, 0) - np.roll(z, 1, 0), np.roll(z, -1, 1) - np.roll(z, 1, 1)) / (2 * px); g = np.maximum(g, .9 / ech); return np.exp(-(z / g / w) ** 2)
y, x = np.mgrid[:n, :n] * px; X = np.c_[(x + .35 * bruit(3.4)).ravel(), (y + .35 * bruit(3.4)).ravel()] % L; k = int(L / 1.75); a, b = np.mgrid[:k, :k]; P_ = (np.c_[a.ravel(), b.ravel()] + .5 + .85 * (rng.random((k * k, 2)) - .5)) * L / k; d, i = cKDTree(P_, boxsize=L).query(X, k=2)
e = np.clip((d[:, 1] - d[:, 0]).reshape(n, n) / .62, 0, 1); cel = (1 - e * e * (3 - 2 * e)) * (.55 + .45 * rng.random(k * k)[i[:, 0]].reshape(n, n)); r1, r2 = ride(3.7, .50, 65, .30), ride(3.1, .60, 95, .27); S = np.maximum(np.maximum(.95 * r1, .85 * r2), .9 * cel)
h = -Z * nd.gaussian_filter(S, 1.0, mode="wrap") + .012 * bruit(1.7); gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * px); gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px); print("pente efficace %.1f deg ; creux a bosse %.3f mm" % (np.degrees(np.arctan(np.sqrt((gx ** 2 + gy ** 2).mean()))), np.ptp(h)))
N = np.stack([-gx, -gy, np.ones_like(h)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); Image.fromarray(np.clip(N * 127.5 + 128, 0, 255).astype(np.uint8)).save(O + "detail_cuir4_NORM.png")
c = nd.gaussian_filter(S, 1.0, mode="wrap"); c -= c.mean(); R = np.clip(128 - 30 * c, 0, 255); G = np.clip(128 + 18 * c, 0, 255); Image.fromarray(np.stack([R, G, np.full_like(R, 128)], -1).round().astype(np.uint8)).save(O + "detail_cuir4_COMP.png"); print("ombre", np.percentile(R, (1, 50, 99)).round(0), "rugosite", np.percentile(G, (1, 50, 99)).round(0))
