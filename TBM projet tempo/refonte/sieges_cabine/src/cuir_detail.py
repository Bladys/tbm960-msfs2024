# -*- coding: utf-8 -*-
"""Tuile de grain de cuir, 1024 x 1024 = 64 mm (16 px/mm), raccord parfait : essai pour juger une carte de detail MSFS 2024 (ASOBO_material_detail_map). Apercu, pas une piece livree.
Relief : bosses de 1,3 mm (photo 12 du vrai 960), sillons fins, plis longs dans un sens, pores. Sorties : detail_cuir_NORM.png (vert vers le bas : DirectX) et detail_cuir_COMP.png (128 = neutre)."""
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy import ndimage as nd
O = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/images/"; n, L = 1024, 64.0; px = L / n; rng = np.random.default_rng(960)
def bruit(ech, sx=1.0, sy=1.0, ang=0.0, g=rng):
    """bruit periodique, longueur d'onde ech (mm), etire de sx, sy selon ang"""
    f = np.fft.fftfreq(n, px); fx, fy = np.meshgrid(f, f); c, s = np.cos(ang), np.sin(ang); u, v = (fx * c + fy * s) * sx, (-fx * s + fy * c) * sy; r = np.hypot(u, v); A = np.exp(-((r - 1 / ech) / (.35 / ech)) ** 2); z = np.fft.ifft2(np.fft.fft2(g.standard_normal((n, n))) * A).real; return z / z.std()
y, x = np.mgrid[:n, :n] * px; w1, w2 = bruit(3.0), bruit(3.0); X = np.c_[(x + .22 * w1).ravel(), (y + .22 * w2).ravel()] % L
def cellules(taille, gigue=.75):
    k = int(round(L / taille)); a, b = np.mgrid[:k, :k]; P = (np.c_[a.ravel(), b.ravel()] + .5 + gigue * (rng.random((k * k, 2)) - .5)) * L / k; T = cKDTree(P, boxsize=L); d, i = T.query(X, k=2); return d.reshape(n, n, 2), i.reshape(n, n, 2), k * k
d, i, m = cellules(1.30); e = d[..., 1] - d[..., 0]; haut = .75 + .5 * rng.random(m); bosse = np.clip(e / .42, 0, 1); bosse = bosse * bosse * (3 - 2 * bosse) * haut[i[..., 0]] * (1 - .18 * (d[..., 0] / .65) ** 2)
d2, i2, m2 = cellules(.62); e2 = np.clip((d2[..., 1] - d2[..., 0]) / .20, 0, 1)
pli = bruit(2.6, sx=.28, sy=1.0, ang=np.radians(62)) * .5 + bruit(4.5, sx=.35, sy=1.0, ang=np.radians(48)) * .5; pli = -np.exp(-(pli / .16) ** 2) * np.clip(bruit(14) * .7 + .2, 0, 1)          # sillons longs, par plages
pore = nd.gaussian_filter((rng.random((n, n)) > .9988).astype(float), .9, mode="wrap"); pore /= pore.max()
h = .070 * bosse + .012 * e2 * bosse + .055 * pli - .020 * pore + .010 * bruit(7)          # mm
gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * px); gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px); print("pente efficace %.3f = %.1f deg ; creux a bosse %.3f mm" % (np.sqrt((gx ** 2 + gy ** 2).mean()), np.degrees(np.arctan(np.sqrt((gx ** 2 + gy ** 2).mean()))), h.max() - h.min()))
N = np.stack([-gx, -gy, np.ones_like(h)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)          # y de l'image vers le bas = v du glTF : vert DirectX
Image.fromarray(np.clip(N * 127.5 + 128, 0, 255).astype(np.uint8)).save(O + "detail_cuir_NORM.png")
creux = np.clip(1 - bosse, 0, 1) + .8 * -pli; creux -= creux.mean(); R = np.clip(128 - 46 * creux, 0, 255); G = np.clip(128 + 26 * creux, 0, 255); Image.fromarray(np.stack([R, G, np.full_like(R, 128)], -1).round().astype(np.uint8)).save(O + "detail_cuir_COMP.png"); print("ombre moyenne", R.mean().round(1), "rugosite moyenne", G.mean().round(1))
