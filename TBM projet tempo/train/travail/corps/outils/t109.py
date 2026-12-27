# -*- coding: utf-8 -*-
"""Points communs a deux vues dans la poche gauche : point le plus proche des deux rayons."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sept as S
from t71 import brut, image
from PIL import Image
np.set_printoptions(precision=2, suppress=True); S.CAMS = S.charge("sym")
def croise(k1, p1, k2, p2):
    a, d = S.rayon(k1, p1); b, e = S.rayon(k2, p2); M = np.stack([d, -e], 1); t = np.linalg.lstsq(M, b - a, rcond=None)[0]; P, Q = a + d * t[0], b + e * t[1]; return (P + Q) / 2, np.linalg.norm(P - Q)
rg, tg = "R:2.9,27.3,.9:1000:90", "T:2.7,28.4,1.3:1500:0"
for n, r, t in (("eclat haut", (680, 95), (655, 400)), ("eclat bas", (700, 125), (685, 445)), ("eclat milieu", (690, 105), (668, 420))): print(n, croise("R", brut(rg, *r), "T", brut(tg, *t)))
L = [image("A:-2.6,26.4,.6:1200:90", 1000, 1.3), image("B:2.6,26.4,.6:1200:-90", 1000, 1.3)]
w = Image.new("RGB", (2000, 1000))
for i, a in enumerate(L): w.paste(a, (1000 * i, 0))
w.save(S.REF + "w135.jpg", quality=93)
