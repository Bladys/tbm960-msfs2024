"""lit_cadre.py <version> : pieces fixes du cadre de la porte pilote (repere H, pouces), lues dans une copie des sources de l'avion. Ecrit cadre_<version>.npz."""
import os, sys, types
from unittest.mock import MagicMock
ICI = os.path.dirname(os.path.abspath(__file__)); v = sys.argv[1]; S = os.path.join(ICI, v, "src")
for m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree", "mathutils.kdtree"): sys.modules[m] = MagicMock()
import numpy as _n
class Matrix(_n.ndarray):
    def __new__(c, x): return _n.asarray(x, float).view(c)
    @staticmethod
    def Rotation(w, n, ax):
        k = {"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}.get(ax, ax) if isinstance(ax, str) else ax; k = _n.array(k, float) / _n.linalg.norm(k); K = _n.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); M = _n.eye(4); M[:3, :3] = _n.eye(3) + _n.sin(w) * K + (1 - _n.cos(w)) * K @ K; return Matrix(M[:n, :n])
    @staticmethod
    def Translation(v): M = _n.eye(4); M[:3, 3] = v; return Matrix(M)
    @staticmethod
    def Diagonal(v): return Matrix(_n.diag(v))
    @staticmethod
    def Identity(n): return Matrix(_n.eye(n))
    def to_4x4(s): M = _n.eye(4); M[:s.shape[0], :s.shape[1]] = s; return Matrix(M)
sys.modules["mathutils"].Matrix = Matrix
sys.dont_write_bytecode = True; sys.path[:0] = [os.path.join(S, "fuselage"), S]; sys.argv = sys.argv[:1]; os.environ["PP"] = "cadre"
import numpy as np, pieces_fus_porte_pilote as P
R = {}
for f in ("cadre", "habillage", "seuil"):
    for d in getattr(P, f)():
        p = d["p"]; T = np.array([(q[0], q[i], q[i + 1]) for q in p.f for i in range(1, len(q) - 1)], int); R[d["nom"] + "|v"] = np.asarray(p.v, float); R[d["nom"] + "|t"] = T; V = R[d["nom"] + "|v"]; print("%-22s %5d tri  x %6.2f %6.2f  y %6.2f %6.2f  a %7.2f %7.2f" % (d["nom"], len(T), *[z for k in range(3) for z in (V[:, k].min(), V[:, k].max())]))
np.savez(os.path.join(ICI, "cadre_%s.npz" % v), **R)
