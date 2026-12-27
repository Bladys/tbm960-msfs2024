# -*- coding: utf-8 -*-
"""Courbes de niveau de gris d'une photo, avec des lignes de l'espace reportees dessus : t122.py sortie "vue:x,y,z:largeur:rot" n1,n2,... ; lignes LG definies ici, selon la vue."""
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/outils")
import numpy as np, sept as S
from PIL import Image, ImageDraw, ImageFilter
from t71 import VueF, case, D
S.CAMS = S.charge("sym"); reel = lambda y: 21.79 + (y - 21.95) / .94; FG = lambda y: np.interp(y, (24.80, 25.0, 28.6), (.375, .56, 3.98))
XG = lambda y: np.interp(y, (24.28, 24.47, 24.65, 24.85, 25.22, 25.67, 25.90, 26.16, 26.35), (2.00, 2.09, 2.24, 2.46, 2.93, 3.50, 3.80, 4.20, 4.72))
sortie, q = sys.argv[1], sys.argv[2]; NIV = [float(v) for v in sys.argv[3].split(",")]; k, V, x0, y0, l, rot = case(q); t = 1400
def vers(P): p = S.proj(k, P)[0] * 4; x, y = p[0] - x0, p[1] - y0; X, Y = {90: (y, l - x), -90: (l - y, x), 0: (x, y)}[rot]; return X * t / l, Y * t / l
im = V.im.crop((x0, y0, x0 + l, y0 + l)).rotate(rot, expand=True).resize((t, t), Image.LANCZOS); g = np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(9))).astype(float); a = np.asarray(im).astype(float) * .5
COL = ((0, 0, 255), (0, 160, 255), (0, 255, 160), (160, 255, 0), (255, 255, 0), (255, 120, 0), (255, 0, 0), (255, 0, 255))
for niv, col in zip(NIV, COL): m = g > niv; e = (m[1:, :-1] != m[:-1, :-1]) | (m[:-1, 1:] != m[:-1, :-1]); a[:-1, :-1][e] = col
im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im); s = -1 if "-" in q.split(":")[1].split(",")[0] else 1
def ligne(P, col, nom=""): L = [vers(p) for p in P]; d.line(L, fill=col, width=2); d.text(L[-1], nom, fill=col)
for y in np.arange(24.5, 28.6, .5): p = vers((s * 1.8, reel(y), 0)); d.line([(p[0] - 12, p[1]), (p[0] + 12, p[1])], fill=(255, 255, 255)); d.text((p[0] + 14, p[1] - 6), "K%.1f z0" % y, fill=(255, 255, 255))
for y in (25.5, 26.5, 27.5):
    for z in (-.5, .5, 1.0): p = vers((s * 1.75, reel(y), z)); d.ellipse([p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3], outline=(255, 255, 255)); d.text((p[0] + 4, p[1]), "%.1f" % z, fill=(255, 255, 255))
ligne([(s * XG(y), reel(y), FG(y)) for y in np.arange(24.4, 26.3, .1)], (255, 255, 255), "bord avant"); ligne([(s * XG(y), reel(y), FG(y) - .30) for y in np.arange(24.8, 26.3, .1)], (255, 200, 255), "arete")
im.save(D + sortie, quality=92); print(im.size)
