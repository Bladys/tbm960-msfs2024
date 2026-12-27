# -*- coding: utf-8 -*-
"""Petits equipements deja presents dans CABINE_MESH : place, taille, triangles et image peinte (decoupe dans la planche)."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from cabine_morceaux import *
import numpy as np
from lumiere import carte, MOI
from PIL import Image, ImageDraw
V, U, N, c, ar, au, col, S = morceaux(); A = Image.fromarray(carte("TBM960_CABINE_ALBD.png")); W = A.width; L = []
for k in range(c.max() + 1):
    g = c == k; x = V[g].reshape(-1, 3); a, b = x.min(0), x.max(0); m = (a + b) / 2; s = ar[g].sum() * 1e4
    if s < 450 and max(b - a) < .30 and not (-.52 < m[0] < .52 and m[1] < .30 and m[2] < -4.2 and abs(m[0]) < .46) or k in (164, 330, 231, 259, 19): L.append((k, int(g.sum()), s, a, b, U[g]))
L = [e for e in L if e[2] > 3]; L.sort(key=lambda e: (e[3][1] < .25, e[3][0] > 0, e[3][2])); print(len(L)); n = 9; F = Image.new("RGB", (n * 170, 170 * ((len(L) + n - 1) // n)), (60, 60, 70)); D = ImageDraw.Draw(F)
for i, (k, t, s, a, b, u) in enumerate(L):
    q = u.reshape(-1, 2) * W; x0, y0, x1, y1 = q[:, 0].min(), q[:, 1].min(), q[:, 0].max(), q[:, 1].max(); z = A.crop((int(x0), int(y0), int(np.ceil(x1)) + 1, int(np.ceil(y1)) + 1)); f = min(155 / z.width, 110 / z.height); z = z.resize((max(1, int(z.width * f)), max(1, int(z.height * f))), Image.NEAREST); X0, Y0 = 6 + 170 * (i % n), 6 + 170 * (i // n); F.paste(z, (X0, Y0)); D.text((X0, Y0 + 114), "%d : %d t %.0f cm2" % (k, t, s), fill="yellow"); D.text((X0, Y0 + 127), "x%.2f y%.2f z%.2f" % tuple((a + b) / 2), fill="yellow"); D.text((X0, Y0 + 140), "mm %d %d %d" % tuple((1e3 * (b - a)).round()), fill="yellow")
F.save(MOI + "images/petits_equipements.png"); print(F.size)
