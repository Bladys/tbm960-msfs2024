# -*- coding: utf-8 -*-
"""Poche gauche sur B : courbes de niveau de gris de la photo, et lignes ou l'angle en plan du conge passe par 57 degres pour plusieurs peaux (z de la peau verticale, rayon du conge)."""
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/outils")
import numpy as np, sept as S
from PIL import Image, ImageDraw, ImageFilter
from t71 import VueF, case, D
S.CAMS = S.charge("sym")
q = "B:2.4,26.6,.4:1100:-90"; k, V, x0, y0, l, rot = case(q); t = 1400
def vers(P): p = S.proj(k, P)[0] * 4; x, y = p[0] - x0, p[1] - y0; X, Y = {90: (y, l - x), -90: (l - y, x), 0: (x, y)}[rot]; return X * t / l, Y * t / l
im = V.im.crop((x0, y0, x0 + l, y0 + l)).rotate(rot, expand=True).resize((t, t), Image.LANCZOS); g = np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(8))).astype(float); a = np.asarray(im).astype(float) * .55
for niv, col in ((215, (0, 0, 255)), (225, (0, 160, 255)), (235, (0, 255, 160)), (245, (255, 255, 0)), (252, (255, 120, 0))):
    m = (g > niv); e = (m[1:, :-1] != m[:-1, :-1]) | (m[:-1, 1:] != m[:-1, :-1]); a[:-1, :-1][e] = col
im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im); reel = lambda y: 21.79 + (y - 21.95) / .94
plan = lambda y, z: (1.82 - .058 * np.clip(y - 24.5, -1, 3.6) + .174 * z) / .985
for zv, r, col in ((.74, .3, (255, 0, 0)), (.95, .3, (255, 0, 255)), (.95, .8, (255, 255, 255)), (.74, .8, (0, 255, 255))):
    L = [(plan(y, zv - .455 * r) + .161 * r, reel(y), zv - .455 * r) for y in np.arange(26.2, 27.81, .1)]; d.line([vers(P) for P in L], fill=col, width=3); d.text(vers(L[-1]), "z%.2f r%.1f" % (zv, r), fill=col)
FG = lambda y: np.interp(y, (24.80, 25.0, 28.6), (.375, .56, 3.98))
for dz, col in ((-.66, (255, 0, 0)), (-.90, (255, 120, 120))):
    L = [(plan(y, FG(y) + dz - .1) + .05, reel(y), FG(y) + dz - .1) for y in np.arange(24.8, 26.01, .1)]; d.line([vers(P) for P in L], fill=col, width=3)
im.save(D + "w163.jpg", quality=92); print(im.size)
