"""Mesures sur la video : pixel -> point de la face interne de la porte gauche ouverte (s, y ferme, l), et l'inverse. Sans Blender."""
import sys, os, json, math
from unittest.mock import MagicMock
sys.dont_write_bytecode = True
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"
SRC = os.environ.get("SRC", W + "/nez3/portes/src")
for m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"): sys.modules[m] = MagicMock()
sys.modules["mathutils.geometry"].tessellate_polygon = lambda b: []
sys.path.insert(0, SRC)
import numpy as np, formes, geo
def tra(x=0, y=0, z=0):
    M = np.eye(4); M[:3, 3] = (x, y, z); return M
def rot(a, d):
    c, s = np.cos(np.radians(d)), np.sin(np.radians(d)); M = np.eye(4); i, j = {"X": (1, 2), "Y": (2, 0), "Z": (0, 1)}[a]; M[i, i] = M[j, j] = c; M[i, j] = -s; M[j, i] = s; return M
geo.tra = formes.tra = tra; geo.rot = formes.rot = rot
import pieces_capot as PC, pieces_alentour as PA
PC.tra = PA.tra = tra; PC.rot = PA.rot = rot
C9 = json.load(open(W + "/compartiment/cams9.json"))
A_S = -3.85
def vr(X):                                      # repere du modele -> echelle axiale des cameras de la video
    X = np.array(X, float).reshape(-1, 3); X[:, 2] = 1.03413 * X[:, 2] + 1.280; return X
def rv(X):
    X = np.array(X, float).reshape(-1, 3); X[:, 2] = (X[:, 2] - 1.280) / 1.03413; return X
def proj(im, X):
    c = C9[im]; X = vr(X); Xc = (np.array(c["R"]) @ (X - np.array(c["C"])).T); u = Xc[:2] / Xc[2]; r2 = (u ** 2).sum(0); u = u * (1 + c["k1"] * r2)
    return np.stack([c["cx"] + c["f"] * u[0], c["cy"] + c["f"] * u[1], Xc[2]], 1)
def rayon(im, P):
    """centre et directions (repere du modele, echelle video) des rayons des pixels P"""
    c = C9[im]; P = np.array(P, float).reshape(-1, 2); q = np.stack([(P[:, 0] - c["cx"]) / c["f"], (P[:, 1] - c["cy"]) / c["f"]], 1); u = q.copy()
    for _ in range(20): u = q / (1 + c["k1"] * (u ** 2).sum(1))[:, None]
    D = np.c_[u, np.ones(len(u))] @ np.array(c["R"]); return np.array(c["C"]), D / np.linalg.norm(D, axis=1)[:, None]
def grille(ang, d=.14, ns=40, nl=70, l0=2.9, l1=29.5):
    f = W + "/nez3/portes/outils/grille_%.2f.npz" % d
    if os.path.exists(f): z = np.load(f); S, L, X = z["S"], z["L"], z["X"]
    else:
        S = np.linspace(32.0, 70.2, ns); L = np.linspace(l0, l1, nl); X = np.array([[PC.pt(s, l, 1, d) for l in L] for s in S]); np.savez(f, S=S, L=L, X=X)
    T = PC.tourne_porte(X.reshape(-1, 3), 1, ang).reshape(len(S), len(L), 3); return S, L, X, T
_g = {}
def sur_porte(im, P, ang=86.0, d=.14):
    """pixels -> (s, l, x ferme, y ferme) sur la face a la profondeur d"""
    from scipy.interpolate import LinearNDInterpolator
    k = (im, ang, d)
    if k not in _g:
        S, L, X, T = grille(ang, d); q = proj(im, T.reshape(-1, 3)); c = C9[im]; ok = (q[:, 2] > 1) & (q[:, 0] > -900) & (q[:, 0] < c["taille"][0] + 900) & (q[:, 1] > -1200) & (q[:, 1] < c["taille"][1] + 900)
        SS, LL = np.meshgrid(S, L, indexing="ij"); V = np.stack([SS.ravel(), LL.ravel(), X[..., 0].ravel(), X[..., 1].ravel()], 1); _g[k] = LinearNDInterpolator(q[ok, :2], V[ok])
    return _g[k](np.array(P, float).reshape(-1, 2))
def porte_px(im, s, l, ang=86.0, d=.14):
    return proj(im, PC.tourne_porte(np.atleast_2d(PC.pt(s, l, 1, d)), 1, ang).reshape(-1, 3))[0]
