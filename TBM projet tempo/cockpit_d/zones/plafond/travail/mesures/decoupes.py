# -*- coding: utf-8 -*-
"""Retrouve la place des agrandissements dans les images entieres."""
import numpy as np, json, os
from PIL import Image
from scipy.signal import fftconvolve
V = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos/brouillon/vid/"
def ncc(B, A):
    a = A - A.mean(); n = a.size; o = np.ones_like(A); s = fftconvolve(B, a[::-1, ::-1], "valid"); m = fftconvolve(B, o, "valid"); m2 = fftconvolve(B * B, o, "valid"); v = np.maximum(m2 - m * m / n, 1e-3); return s / np.sqrt(v * (a * a).sum())
def cherche(z, v):
    a = Image.open(V + z).convert("L"); b = Image.open(V + v).convert("L"); f = .2; best = (-1,); B = np.asarray(b.resize((int(b.width * f), int(b.height * f)), Image.BOX), float)
    for s in np.arange(.24, 1.0, .02):
        w, h = int(a.width * s * f), int(a.height * s * f)
        if w < 12 or w >= B.shape[1] or h >= B.shape[0]: continue
        A = np.asarray(a.resize((w, h), Image.BOX), float); r = ncc(B, A); i = np.unravel_index(r.argmax(), r.shape)
        if r[i] > best[0]: best = (r[i], s, i[1] / f, i[0] / f)
    c, s0, x0, y0 = best; f = .5; B = np.asarray(b.resize((int(b.width * f), int(b.height * f)), Image.BOX), float); best = (-1,)
    for s in np.arange(s0 - .02, s0 + .021, .0025):
        w, h = int(round(a.width * s * f)), int(round(a.height * s * f)); A = np.asarray(a.resize((w, h), Image.BOX), float); X = max(0, int((x0 - 24) * f)); Y = max(0, int((y0 - 24) * f)); S = B[Y:Y + h + int(48 * f) + 2, X:X + w + int(48 * f) + 2]
        if S.shape[0] < h or S.shape[1] < w: continue
        r = ncc(S, A); i = np.unravel_index(r.argmax(), r.shape)
        if r[i] > best[0]: best = (float(r[i]), float(s), float((i[1] + X) / f), float((i[0] + Y) / f))
    print(z, v, "corr %.4f echelle %.4f place %.0f %.0f" % best, flush=True); return best
R = {z: cherche(z, v) for z, v in (("Z_2376_ext.png", "V0XP_2376s.png"), ("Z_2376_elec.png", "V0XP_2376s.png"), ("Z_2402_moteur.png", "V0XP_2402s.png"), ("Z_2402_elt.png", "V0XP_2402s.png"), ("Z_2643_barre.png", "V0XP_2643s.png"))}
json.dump(R, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "decoupes.json"), "w"))
