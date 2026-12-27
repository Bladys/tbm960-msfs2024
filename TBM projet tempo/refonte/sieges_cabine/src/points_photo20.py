# -*- coding: utf-8 -*-
"""Vrai siege arriere gauche (photo 20, AOPA) : pas des points et des trous, largeur du ruban ; et planche de reference pour la qualite visee."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; im = Image.open(T + "cockpit_d/cabine/images/20_aopa_siege_arriere_porte.jpg").convert("RGB"); A = np.asarray(im).astype(float) / 255
R = A[..., 0] - .5 * (A[..., 1] + A[..., 2])          # le fil est rouge et clair
def couture(nom, P, demi=5, kmin=4, kmax=24, sig=5):
    P = np.array(P, float); xs = np.arange(P[0, 0], P[-1, 0]); y0 = np.interp(xs, P[:, 0], P[:, 1]); H = R - nd.gaussian_filter(R, sig); M = nd.gaussian_filter1d(nd.maximum_filter1d(H, 9, axis=1), 2, axis=1); ys = []
    for x, yb in zip(xs, y0): Y = np.arange(int(yb) - demi, int(yb) + demi + 1); ys.append(Y[np.argmax(M[Y, int(x)])])
    ys = nd.gaussian_filter1d(nd.median_filter(np.array(ys, float), 21), 5); d = np.r_[0, np.cumsum(np.hypot(np.diff(xs), np.diff(ys)))]; s = np.arange(0, d[-1], .25); X, Y = np.interp(s, d, xs), np.interp(s, d, ys)
    p = np.max([nd.map_coordinates(R, [Y + k, X], order=1) for k in (-1, -.5, 0, .5, 1)], axis=0); p = p - nd.gaussian_filter1d(p, 40)
    for i, z in enumerate(np.array_split(np.arange(len(s)), 3)):
        q = p[z]; q = q - q.mean(); ac = np.correlate(q, q, "full")[len(q) - 1:]; ac /= ac[0]; a, b = kmin * 4, kmax * 4; k = a + np.argmax(ac[a:b]); print(nom, "tiers", i + 1, "x %.0f a %.0f" % (X[z[0]], X[z[-1]]), "pas %.2f px r %.2f" % (k * .25, ac[k]))
couture("assise, ligne du haut", [(520, 1722), (640, 1689), (800, 1662), (960, 1645), (1100, 1632)]); couture("assise, ligne du bas", [(520, 1775), (640, 1738), (800, 1704), (960, 1683), (1100, 1666)])
for x in (600, 700, 800, 900, 1000, 1080):
    c = A[1560:1840, x - 1:x + 2].mean(1); r = c[:, 0] - np.maximum(c[:, 1], c[:, 2]); y = np.arange(1560, 1840)[r > .55]; print("x", x, "ruban de", y.min() if len(y) else None, "a", y.max() if len(y) else None)
im.crop((300, 1380, 1200, 2160)).save(T + "refonte/sieges_cabine/images/vrai_siege_arriere_porte.png")
im.crop((560, 1600, 860, 1800)).resize((1200, 800), Image.LANCZOS).save(T + "refonte/sieges_cabine/images/tmp_points20.png")
