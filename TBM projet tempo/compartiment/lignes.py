"""lignes 3D de mon capot (repere H : x gauche, y haut, a vers le nez), pour les superposer aux photos."""
import sys
from unittest.mock import MagicMock
for m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"): sys.modules.setdefault(m, MagicMock())
sys.path.insert(0, "H:/TBM 980/TBM 960/source"); sys.dont_write_bytecode = True
import numpy as np, pieces_capot as PC, cotes_moteur as K
A = lambda s: -3.85 - s
def surf(s, y, c=1):
    """point de la peau exterieure a la hauteur y, cote c."""
    s = np.atleast_1d(np.asarray(s, float)); y = np.broadcast_to(np.asarray(y, float), s.shape); out = []
    for a, b in zip(s, y):
        S = np.asarray(PC.section(a)); P = S[:, :2] if S.ndim == 2 else S; out.append(P)
    return out
if __name__ == "__main__":
    S = np.asarray(PC.section(50.0)); print(S.shape, S[:3], S[-3:]); print("abscisse", PC.abscisse(50.0, y=-6.0)); p = PC.pt(50.0, PC.abscisse(50.0, y=-6.0), 1); print(p); print("demi", PC.demi(50.0), "haut", PC.haut(50.0), "bas", PC.bas(50.0))
def courbes(c=1, coul="#ff2020"):
    L = {}; ys = np.r_[np.linspace(-6.1, 9, 26)]
    def au_x(s, x): return PC.pt(s, PC.abscisse(s, x=x), c)
    av = [PC.pt(PC.sj(y), PC.abscisse(PC.sj(y), y=y), c) for y in ys]; s = 31.9; av += [au_x(s + .1, x) for x in np.linspace(17.5, 3.365, 12)]
    ar = [PC.pt(69.3, PC.abscisse(69.3, y=y), c) for y in np.linspace(-7.28, 9, 26)] + [au_x(69.3, x) for x in np.linspace(20.5, 3.365, 14)]
    L["porte_av"] = np.array(av); L["porte_ar"] = np.array(ar); L["porte_bas"] = np.array([PC.pt(q, PC.abscisse(q, y=PC.yd(q)), c) for q in np.linspace(31.4, 69.3, 24)]); L["charniere"] = np.array([au_x(q, 3.365) for q in np.linspace(32, 69.3, 20)])
    for n, q in (("joint_ar", 69.3), ("joint_av", 31.3), ("cone", .3)):
        D = np.asarray(PC.demi(q)) if q > 4 else np.asarray(PC.haut(q)); L[n] = np.c_[D * [c, 1], np.full(len(D), A(q))]
    w = np.linspace(0, 2 * np.pi, 49); L["decoupe"] = np.array([PC.pt(PC.DEC_S + PC.DEC_R * np.cos(t), PC.abscisse(PC.DEC_S + PC.DEC_R * np.cos(t), y=PC.DEC_Y + PC.DEC_R * np.sin(t)), c) for t in w])
    return L
