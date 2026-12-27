# -*- coding: utf-8 -*-
"""Tete : meme points lus sur la fonderie (vue F) et sur la photo du 960 avec la pose fournie et la pose recalee."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, rayons as Ra
from t91 import vers_photo
from t71 import brut
from pose960 import depart, Rot
np.set_printoptions(precision=2, suppress=True); X = {"fournie": depart(), "recalee": np.array(json.load(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/ref/cam_aopa_corps.json"))["x"])}
def sur(x, m, axe, val):
    R = Rot.from_rotvec(x[:3]).as_matrix(); d = R.T @ np.array([(m[0] - 4043 / 2) / x[6], (m[1] - 6061 / 2) / x[6], 1.0]); return x[3:6] + d * (val - x[3 + axe]) / d[axe]
def cyl(x, m, r, z0=1.8):
    """intersection avec le cylindre d'axe Y et de rayon r, cote avant"""
    R = Rot.from_rotvec(x[:3]).as_matrix(); d = R.T @ np.array([(m[0] - 4043 / 2) / x[6], (m[1] - 6061 / 2) / x[6], 1.0]); c = x[3:6]; a = d[0] ** 2 + d[2] ** 2; b = c[0] * d[0] + c[2] * d[2]; q = c[0] ** 2 + c[2] ** 2 - r * r; D = b * b - a * q
    return c + d * (-b - np.sqrt(D)) / a if D > 0 else np.full(3, np.nan)
def cylF(m, r):
    c, d = Ra.rayon("F", *m); a = d[0] ** 2 + d[2] ** 2; b = c[0] * d[0] + c[2] * d[2]; q = c[0] ** 2 + c[2] ** 2 - r * r; D = b * b - a * q; return c + d * (-b - np.sqrt(D)) / a if D > 0 else np.full(3, np.nan)
if __name__ == "__main__":
    z, zz = "28kemb:0,25.2,1.9:2.2", "28kemb:0,25.0,1.0:4.6"; f1, f2 = "F:0,24.9,1.9:760:-90", "F:0,27.4,2.6:1500:-90"
    print("960 : pave et bague, sur le cylindre r 1.90 (pave) et 1.86 (bague)")
    for n, X_, Y_, r in (("pave haut gauche", 300, 430, 1.9), ("pave haut droite", 722, 418, 1.9), ("pave bas gauche", 312, 668, 1.9), ("pave bas droite", 722, 662, 1.9), ("1er trait", 500, 512, 1.9), ("bague haut milieu", 500, 677, 1.86), ("bague bas milieu", 480, 768, 1.86), ("bague haut a g", 100, 765, 1.86), ("bague haut a d", 900, 760, 1.86)):
        m = vers_photo(z, X_, Y_); print("  %-20s" % n, {k: cyl(x, m, r) for k, x in X.items()})
    print("960 : bords des goussets, plan Z = 0,3")
    for n, X_, Y_ in (("g haut", 1000 - 1000, 325), ("g 1", 1060 - 1000, 382), ("g 2", 1120 - 1000, 432), ("g 3", 1180 - 1000, 490), ("g 4", 1222 - 1000, 545), ("d haut", 2000 - 1000, 265), ("d 1", 1950 - 1000, 335), ("d 2", 1900 - 1000, 412), ("d 3", 1850 - 1000, 480), ("d 4", 1815 - 1000, 532)):
        m = vers_photo(zz, X_, Y_); print("  %-20s" % n, {k: sur(x, m, 2, .3) for k, x in X.items()})
    print("fonderie F : pave (r 1.90)")
    for n, X_, Y_ in (("haut gauche", 282, 500), ("haut droite", 690, 520), ("bas gauche (cache)", 215, 745), ("bas droite", 640, 880), ("texte G1589", 510, 540), ("texte 21268", 500, 590), ("texte 7175", 430, 655), ("texte L53528", 440, 700), ("texte 342", 565, 800)):
        print("  %-20s" % n, cylF(brut(f1, X_, Y_), 1.9))
    print("fonderie F : oblong (Z 2.7)"); [print("  %-20s" % n, Ra.sur_z("F", *brut(f2, a, b), 2.7)) for n, a, b in (("bout gauche", 135, 340), ("bout droit", 430, 425), ("haut", 270, 330), ("bas", 290, 410))]
