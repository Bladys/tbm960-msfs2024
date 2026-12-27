import contextlib, io, sys
from unittest.mock import MagicMock
for m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"): sys.modules[m] = MagicMock()
with contextlib.redirect_stdout(io.StringIO()):
    import mesure as M
sys.path.insert(0, "src")
import numpy as np, pieces_capot as PC
from scipy.optimize import least_squares
def R(im, u):
    o, d = M.rayon(im, np.array(u, float)); f = lambda P: np.array([P[0], P[1], M.SM(-3.85 - P[2])]); a = f(o); b = f(o + d * 100); return a, (b - a) / np.linalg.norm(b - a)       # repere (x, y, s modele)
L = {"854": [(657.6, 0), (704.7, 216)], "934": [(618.9, 0), (675.0, 266.4)]}
P = {}
for im, (a, b) in L.items():
    o, d1 = R(im, a); _, d2 = R(im, b); n = np.cross(d1, d2); n /= np.linalg.norm(n); P[im] = (n, n @ o); print(im, "camera", o.round(1), "plan", n.round(3), "distance du crochet au plan", round(float(n @ np.array([20.4, 10.8, 65.0]) - n @ o), 2))
d = np.cross(P["854"][0], P["934"][0]); d /= np.linalg.norm(d); d = d if d[1] > 0 else -d; print("direction (854, 934)", d.round(3), "angle entre plans", np.degrees(np.arccos(abs(P["854"][0] @ P["934"][0]))).round(1))
# point haut : intersection du plan 854 (passant par le crochet) avec la face interieure de la porte ouverte
H = np.array([20.4, 10.8, 65.0]); a, u = PC.charniere(1)
def ouvert(s, y, d, ang):
    q = PC.pt(s, PC.abscisse(s, y=y), 1, d); w = PC.tourne_porte(np.array([q, q]), 1, ang)[0]; return np.array([w[0], w[1], -3.85 - w[2]])
for ang in (95, 105, 115):
    for s in (46, 50, 54, 58, 62):
        for y in (-2, 2.6, 6):
            X = ouvert(s, y, 1.4, ang); v = X - H; v2 = v / np.linalg.norm(v); e1 = np.degrees(np.arcsin(abs(P["854"][0] @ v2))); e2 = np.degrees(np.arcsin(abs(P["934"][0] @ v2)))
            if e1 < 3 or e2 < 3: print(ang, s, y, X.round(1), "L %.1f" % np.linalg.norm(v), "hors plan 854 %.1f deg, 934 %.1f deg" % (e1, e2))
print("---- 846")
def proj(im, X): return M.pj(M.Q[im], M.vraie(X), im)[0]
l0, l1 = np.array([368.4, 0.0]), np.array([292.0, 118.8]); t = (l1 - l0) / np.linalg.norm(l1 - l0); n = np.array([-t[1], t[0]])
o, dh = R("846", (250, 200)); print("camera 846", o.round(1))
for ang in (100, 105, 110):
    for s in (54, 57, 60):
        for y in (-2, 1, 3.5, 6):
            X = ouvert(s, y, 1.4, ang); u = proj("846", X); w = X - o; h = w @ dh; e = X - (o + dh * h); v = X - H; v2 = v / np.linalg.norm(v)
            print(ang, s, y, X.round(1), "854 %.1f 934 %.1f deg" % tuple(np.degrees(np.arcsin(abs(P[i][0] @ v2))) for i in ("854", "934")), "| 846 : pixel", u.round(0), "ecart a la ligne %.0f px" % ((u - l0) @ n), "longueur mini pivot-crochet %.1f" % np.linalg.norm(e))
# joint du telescope vu sur 854
j, dj = R("854", (668.4, 46.8)); O = ouvert(57, 2.0, 1.4, 105); v = (O - H) / np.linalg.norm(O - H); A = np.stack([v, -dj], 1); k = np.linalg.lstsq(A, j - H, rcond=None)[0]; print("joint a %.1f in du crochet ; longueur totale %.1f" % (k[0], np.linalg.norm(O - H)))
