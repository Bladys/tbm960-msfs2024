# -*- coding: utf-8 -*-
"""Cible : pas des trous du panneau central et largeur du jonc / de la couture basse, en pixels d'origine."""
import numpy as np
from PIL import Image, ImageDraw, ImageOps
from scipy import ndimage as nd
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; O = T + "refonte/sieges_cabine/images/"
im = Image.open(T + "pause_2412/retour_2512/cible_10_qualite_des_sieges.png").convert("RGB"); G = np.asarray(im).astype(float) @ [.2126, .7152, .0722]
def zoom(b, k, g=True):
    a, y0, c, d = b; q = G[y0:d, a:c]; h = q - nd.gaussian_filter(q, 9); z = Image.fromarray(np.clip(128 + h * 9, 0, 255).astype(np.uint8)).resize(((c - a) * k, (d - y0) * k), Image.BICUBIC).convert("RGB"); D = ImageDraw.Draw(z)
    for x in range((a // 20 + 1) * 20, c, 20): D.line([((x - a) * k, 0), ((x - a) * k, 10)], fill=(255, 160, 0)); D.text(((x - a) * k + 2, 8), str(x), fill=(255, 160, 0))
    for y in range((y0 // 20 + 1) * 20, d, 20): D.line([(0, (y - y0) * k), (10, (y - y0) * k)], fill=(255, 160, 0)); D.text((12, (y - y0) * k - 6), str(y), fill=(255, 160, 0))
    return z
a = zoom((90, 205, 330, 310), 5); b = zoom((640, 318, 760, 350), 5); a.save(O + "zoom_cible_trous.png"); print(a.size)
# trous : minima locaux du detail
b = (110, 212, 320, 300); q = G[b[1]:b[3], b[0]:b[2]]; h = nd.gaussian_filter(q, .7) - nd.gaussian_filter(q, 4); m = (h == nd.minimum_filter(h, 5)) & (h < -1.6); ys, xs = np.nonzero(m); P = np.c_[xs + b[0], ys + b[1]]; print(len(P), "creux ; contraste median %.1f niveaux" % -np.median(h[m]))
from scipy.spatial import cKDTree
d, i = cKDTree(P).query(P, k=7); V = (P[i[:, 1:]] - P[:, None]).reshape(-1, 2); V = V[np.hypot(*V.T) < 40]; H, ex, ey = np.histogram2d(V[:, 0], V[:, 1], bins=[np.arange(-40.5, 41, 3), np.arange(-20.5, 21, 3)]); H = nd.gaussian_filter(H, .8); k = np.argsort(-H.ravel())[:12]
for j in k: x, y = np.unravel_index(j, H.shape); print("ecart (%.0f, %.0f) px : %.1f" % ((ex[x] + ex[x + 1]) / 2, (ey[y] + ey[y + 1]) / 2, H[x, y]))
