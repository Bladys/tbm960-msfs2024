"""Projette les joints du capot sur les photos calibrees du cote droit (N961PG) et du cote gauche (N330KT, N960DH, F-HAHF)."""
import sys, os
from unittest.mock import MagicMock
for n in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"):
    sys.modules[n] = MagicMock()
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ICI, "src")); sys.path.insert(1, os.path.join(ICI, "../fuselage/pointage")); sys.path.append(os.path.join(ICI, "../fuselage/src"))
import numpy as np
import pieces_capot as PC
from calque import calque, proj
def ligne(s, c, y0, y1, n=40):
    return np.array([PC.pt(s if np.isscalar(s) else s(y), PC.abscisse(s if np.isscalar(s) else s(y), y=y), c) for y in np.linspace(y0, y1, n)])
def bord(yd, c, s0, s1, n=30):
    return np.array([PC.pt(s, PC.abscisse(s, y=yd(s)), c) for s in np.linspace(s0, s1, n)])
if __name__ == "__main__":
    ph, c = sys.argv[1], int(sys.argv[2]); x0, y0, w, h = map(int, sys.argv[3:7])
    yn = lambda s: -5.71 - (s - 32) * .0272
    L = [(ligne(33.85, c, -16, 13), "#00ff00"), (ligne(PC.sj, c, -16, 13), "#ff0000"), (ligne(69.3, c, -16, 13), "#ff0000"), (bord(PC.yd, c, 31.5, 69.3), "#ff0000"), (bord(yn, c, 31.5, 69.3), "#00ff00")]
    L += [(np.array([PC.pt(s, PC.abscisse(s, x=3.35), c) for s in np.linspace(28, 69.3, 30)]), "#ffff00")]
    calque(ph, L, (x0, y0, w, h), sys.argv[7], taille=1500, gamma=1.3, ep=2)
    print(proj(ph, ligne(33.85, c, -6, 10, 3)))
