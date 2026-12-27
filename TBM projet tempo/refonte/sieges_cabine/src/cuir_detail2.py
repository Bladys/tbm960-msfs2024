# -*- coding: utf-8 -*-
"""Deuxieme tuile : grain plisse (rides courtes, sinueuses, orientees, comme sur la cible et la photo 12) au lieu d'une mosaique de cellules. 1024 = 64 mm. Ombre et rugosite faibles."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
O = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/images/"; n, L = 1024, 64.0; px = L / n; rng = np.random.default_rng(961)
def bruit(ech, sx=1.0, sy=1.0, ang=0.0, larg=.45):
    f = np.fft.fftfreq(n, px); fx, fy = np.meshgrid(f, f); c, s = np.cos(ang), np.sin(ang); u, v = (fx * c + fy * s) * sx, (-fx * s + fy * c) * sy; r = np.hypot(u, v); A = np.exp(-((r - 1 / ech) / (larg / ech)) ** 2); z = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * A).real; return z / z.std()
def ride(ech, sx, ang, w): z = bruit(ech, sx, 1.0, np.radians(ang)); g = np.hypot(np.roll(z, -1, 0) - np.roll(z, 1, 0), np.roll(z, -1, 1) - np.roll(z, 1, 1)) / (2 * px) + .15; return np.exp(-(z / g / w) ** 2)          # sillon de demi-largeur w (mm) le long des lignes ou z = 0
plage = np.clip(.65 + .35 * bruit(16), .15, 1.3); r1, r2, r3 = ride(3.1, .55, 65, .16), ride(2.4, .75, 110, .13), ride(1.7, .9, 20, .10); long_ = ride(9, .30, 55, .22) * np.clip(bruit(18), 0, 1.4)
dome = .5 * bruit(2.2, .7, 1, np.radians(70)) + .3 * bruit(1.2)
h = -.050 * plage * np.maximum(np.maximum(r1, .8 * r2), .55 * r3) - .050 * long_ + .010 * dome + .006 * bruit(8); pore = nd.gaussian_filter((rng.random((n, n)) > .9985).astype(float), .8, mode="wrap"); h -= .014 * pore / pore.max()
gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * px); gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px); print("pente efficace %.1f deg ; creux a bosse %.3f mm" % (np.degrees(np.arctan(np.sqrt((gx ** 2 + gy ** 2).mean()))), h.max() - h.min()))
N = np.stack([-gx, -gy, np.ones_like(h)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); Image.fromarray(np.clip(N * 127.5 + 128, 0, 255).astype(np.uint8)).save(O + "detail_cuir2_NORM.png")
c = np.clip(np.maximum(np.maximum(r1, .8 * r2), .55 * r3) * plage + long_, 0, 1.5); c -= c.mean(); R = np.clip(128 - 20 * c, 0, 255); G = np.clip(128 + 14 * c, 0, 255); Image.fromarray(np.stack([R, G, np.full_like(R, 128)], -1).round().astype(np.uint8)).save(O + "detail_cuir2_COMP.png")
print("ombre", np.percentile(R, (1, 50, 99)).round(0), "rugosite", np.percentile(G, (1, 50, 99)).round(0))
