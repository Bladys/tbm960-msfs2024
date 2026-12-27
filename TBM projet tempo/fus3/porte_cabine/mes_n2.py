import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_cabine/src")
import numpy as np, n2, cotes_fuselage as F, surface_fuselage as S
np.set_printoptions(precision=2, suppress=True)
R = n2.rmat(n2.Q[:3]); f = np.exp(n2.Q[6]) * 1000; o = n2.Q[3:6]
def ray(p): d = R.T @ np.array([(p[0] - n2.C0[0]) / f, (p[1] - n2.C0[1]) / f, 1.]); return d
def ax(p, x): d = ray(p); t = (x - o[0]) / d[0]; return o + t * d
disp = lambda q: (np.array(q, float) * 1.14 / 3) + [200, 1230]
import tolerie as T
k, C = F.contour("cabine"); C = T.au_long(C, np.linspace(0, T.longueur(C)[-1], 2400)); P = k.point(C); b = P[(P[:, 1] < -17) & (P[:, 2] < -200) & (P[:, 2] > -235)]; b = b[np.argsort(b[:, 2])]
bord = lambda a: np.array([np.interp(a, b[:, 2], b[:, i]) for i in (0, 1)])
print("bord bas (x,y) :", [(a, bord(a).round(2).tolist()) for a in (-200, -203, -207, -211, -215, -219, -222, -227, -232.8, -235)])
XPL = F.X_PLANCHER
def res(nom, pts, fx):
    for q in pts:
        p = disp(q); a = -215.
        for _ in range(6): X = ax(p, fx(a)); a = X[2]
        print("%-22s px %s -> x %.2f y %.2f a %.2f" % (nom, q, *X))
res("tole haut avant", [(312, 182), (440, 190), (745, 197), (1040, 230)], lambda a: float(XPL(a)))
res("tole haut arriere", [(1040, 247), (1290, 250), (1600, 257), (1860, 267)], lambda a: float(XPL(a)))
res("tole bas arriere", [(1250, 335), (1600, 342), (1850, 332)], lambda a: bord(a)[0] - 1.2)
res("tole bas avant gauche", [(268, 270)], lambda a: bord(a)[0] - 1.2)
res("rouleaux", [(1180, 280), (1665, 305)], lambda a: bord(a)[0] - 1.6)
res("peau bas", [(1250, 398), (1600, 398), (1800, 392)], lambda a: bord(a)[0])
res("axe esc ar", [(1060, 282)], lambda a: 19.6); res("axe esc av", [(385, 215)], lambda a: 21.0)
res("tole bout ar", [(1860, 300)], lambda a: 15.5)
import mouv_fus_escalier as K; print("axe escalier modele", np.round(K.AXE, 2))
