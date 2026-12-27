"""Jeux entre les tubes, gaines et cables de l'entourage (axes et rayons), sans Blender."""
import sys, os, inspect
from unittest.mock import MagicMock
SRC = sys.argv[1] if len(sys.argv) > 1 else "src"; sys.dont_write_bytecode = True
for m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"): sys.modules[m] = MagicMock()
sys.modules["mathutils.geometry"].tessellate_polygon = lambda b: []
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), SRC))
import numpy as np, formes, geo, pieces_alentour as PA
def tra(x=0, y=0, z=0):
    M = np.eye(4); M[:3, 3] = (x, y, z); return M
def rot(a, d):
    c, s = np.cos(np.radians(d)), np.sin(np.radians(d)); M = np.eye(4); i, j = {"X": (1, 2), "Y": (2, 0), "Z": (0, 1)}[a]; M[i, i] = M[j, j] = c; M[i, j] = -s; M[j, i] = s; return M
for m in (geo, formes, PA): m.tra = tra; m.rot = rot
REG = []; vrai = formes.balaye
def balaye(P, r, n=12, fin="inox", *a, **k):
    f = next((x.function for x in inspect.stack()[1:] if x.function not in ("dur", "balaye", "cable", "tuyau", "annelee", "souple")), "?"); REG.append((f, fin, np.asarray(P, float), float(np.max(r)))); return vrai(P, r, n, fin, *a, **k)
for m in (formes, PA): m.balaye = balaye
for f in ("bati_moteur", "rubans_bati", "tubes_prelevement", "vannes_prelevement", "ferrures_vertes", "alternateur_secours", "compresseur_clim", "demarreur_generateur", "durites", "vanne_cloison"):
    getattr(PA, f)()
# volumes ronds ajoutes a la main : axe, rayon
S = lambda n, a, b, r: REG.append((n, "volume", np.array([PA.V(*a) + (PA.V(*b) - PA.V(*a)) * t for t in np.linspace(0, 1, 12)]), r))
A, C = PA.AXE_ALT, PA.AXE_CLIM; e0, e1 = PA.S_COURROIES
S("ALTERNATEUR", (*A, 54.7), (*A, 58.3), 2.66); S("ALTERNATEUR carter ar.", (*A, 57.9), (*A, 58.3), 2.92); S("ALTERNATEUR ventil.", (*A, 58.6), (*A, 59.1), 2.92); D_ = PA.AXE_DEM; S("DEMARREUR poulies", (*D_, 61.6), (*D_, 62.45), 2.7); S("DEMARREUR cannelee", (*D_, 59.8), (*D_, 61.0), 1.9); S("DEMARREUR", (*D_, 63.45), (*D_, 70.2), 3.05); S("DEMARREUR adaptateur", (*D_, 57.6), (*D_, 59.2), 3.9); S("ALTERNATEUR poulie", (*A, 59.4), (*A, e1 + .35), 1.42); S("COMPRESSEUR", (*C, 54.0), (*C, 59.0), 2.25); S("COMPRESSEUR poulie", (*C, 60.15), (*C, e0 + .65), 2.42); S("DEMARREUR", (*PA.AXE_DEM, 63.5), (*PA.AXE_DEM, 70.2), 3.05)
S("PLENUM", (0, 0, 43.5), (0, 0, 53.3), 12.2)
Q1, Q2 = PA._q1(), PA._q2(); L = lambda M, *p: (lambda q: (q[0], q[1], PA.A_S - q[2]))(PA._l(M, *p))
S("ACTIONNEUR moteur", L(Q2, .36, 3.78, -7.9), L(Q2, .36, 3.78, -3.5), 1.1); S("VANNE H", L(Q2, 0, 0, -7.4), L(Q2, 0, 0, 8.4), 1.25); S("VANNE V", L(Q2, 0, -5.0, 0), L(Q2, 0, 2.2, 0), .80); S("VANNE C coiffe", L(Q1, 0, .53, -.9), L(Q1, 0, .53, 2.8), 1.55)
def seg(P):
    P = np.asarray(P); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; d = np.linspace(0, L_[-1], max(3, int(L_[-1] / .2))); return np.stack([np.interp(d, L_, P[:, i]) for i in range(3)], 1)
E = [(f, fi, seg(P), r) for f, fi, P, r in REG]; out = []
bout = lambda P: "(%.1f %.1f %.1f)-(%.1f %.1f %.1f)" % (P[0][0], P[0][1], PA.A_S - P[0][2], P[-1][0], P[-1][1], PA.A_S - P[-1][2])
for i in range(len(E)):
    for j in range(i + 1, len(E)):
        a, b = E[i], E[j]; D = np.linalg.norm(a[2][:, None] - b[2][None], axis=2); u, v = np.unravel_index(D.argmin(), D.shape); g = D[u, v] - a[3] - b[3]
        if g < .06:
            q = (a[2][u] + b[2][v]) / 2; out.append((g, "%6.2f  %-20s %-14s %-40s | %-20s %-14s %-40s en (%.1f, %.1f, s %.1f)" % (g, a[0], a[1], bout(a[2]), b[0], b[1], bout(b[2]), q[0], q[1], PA.A_S - q[2])))
for g, t in sorted(out): print(t)
print(len(E), "tubes")
