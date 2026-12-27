# -*- coding: utf-8 -*-
"""lit_porte.py : lit (sans rien ecrire chez eux) les pieces fixes et mobiles de la porte pilote de la refonte, etat ferme, et les range dans porte_refonte.npz (pouces H, un paquet par piece)."""
import sys, types, os, time, numpy as np; sys.dont_write_bytecode = True
S = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage/"; sys.path.insert(0, S)
try: import bpy
except ImportError:
    b = types.ModuleType("bpy"); b.data = types.SimpleNamespace(objects={}); b.types = types.SimpleNamespace(Object=object); sys.modules["bpy"] = b
    for n in ("bmesh", "mathutils"):
        if n not in sys.modules: sys.modules[n] = types.ModuleType(n)
    m = sys.modules["mathutils"]; import math
    class Matrix:
        @staticmethod
        def Rotation(t, n, axe):
            c, s_ = math.cos(t), math.sin(t); M = np.eye(4); i, j = {"X": (1, 2), "Y": (2, 0), "Z": (0, 1)}[axe] if isinstance(axe, str) else (None, None)
            if i is None: u = np.asarray(axe, float) / np.linalg.norm(axe); K = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]]); M[:3, :3] = np.eye(3) + s_ * K + (1 - c) * K @ K; return M
            M[i, i] = M[j, j] = c; M[i, j], M[j, i] = -s_, s_; return M
        @staticmethod
        def Translation(v): M = np.eye(4); M[:3, 3] = v; return M
    m.Matrix = Matrix; m.Vector = lambda v: np.array(v, float); m.Quaternion = m.Euler = object
    def tess(L):
        """triangulation sans module : Delaunay des points, triangles dont le centre est dans le contour et hors des trous"""
        from scipy.spatial import Delaunay
        def dedans(c, b_): x, y = c[:, 0:1], c[:, 1:2]; a = b_; d = np.roll(b_, -1, 0); g = (a[:, 1] > y) != (d[:, 1] > y); xi = (d[:, 0] - a[:, 0]) * (y - a[:, 1]) / np.where(d[:, 1] == a[:, 1], 1e-12, d[:, 1] - a[:, 1]) + a[:, 0]; return ((g & (x < xi)).sum(1) % 2).astype(bool)
        P = np.array([tuple(v)[:2] for b_ in L for v in b_], float); D = Delaunay(P + 1e-7 * np.random.default_rng(1).standard_normal(P.shape)).simplices; c = P[D].mean(1); k = np.zeros(len(D), bool)
        for b_ in L: k ^= dedans(c, np.array([tuple(v)[:2] for v in b_], float))
        return [tuple(int(x) for x in t) for t in D[k]]
    class Arbre:
        """lancer de rayon simple, en numpy"""
        def __init__(self, V, F):
            V = np.asarray([tuple(v) for v in V], float); T = np.array([(f[0], f[i], f[i + 1]) for f in F for i in range(1, len(f) - 1)]); self.a, self.e1, self.e2 = V[T[:, 0]], V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]; self.n = np.cross(self.e1, self.e2); self.n /= np.maximum(np.linalg.norm(self.n, axis=1, keepdims=True), 1e-15); self.T = T
        @staticmethod
        def FromPolygons(V, F, all_triangles=False, epsilon=0.0): return Arbre(V, F)
        def ray_cast(self, o, d, dist=1e9):
            o, d = np.asarray(o, float), np.asarray(d, float); d = d / np.linalg.norm(d); p = np.cross(d, self.e2); det = (self.e1 * p).sum(1); g = np.abs(det) > 1e-14; dt = np.where(g, det, 1); s_ = o - self.a; u = (s_ * p).sum(1) / dt; q = np.cross(s_, self.e1); v = (q @ d) / dt; t = (self.e2 * q).sum(1) / dt; ok = g & (u > -1e-7) & (v > -1e-7) & (u + v < 1 + 1e-7) & (t > 0) & (t < dist)
            if not ok.any(): return None, None, None, None
            i = int(np.where(ok, t, np.inf).argmin()); return o + d * t[i], self.n[i], i, float(t[i])
        def find_nearest(self, o, dist=1e9): c = self.a + (self.e1 + self.e2) / 3; i = int(np.linalg.norm(c - np.asarray(o, float), axis=1).argmin()); return c[i], self.n[i], i, float(np.linalg.norm(c[i] - o))
    for n_, d_ in (("bvhtree", dict(BVHTree=Arbre)), ("geometry", dict(tessellate_polygon=tess, delaunay_2d_cdt=None)), ("noise", {}), ("kdtree", dict(KDTree=object))):
        x = types.ModuleType("mathutils." + n_); [setattr(x, k, v) for k, v in d_.items()]; setattr(m, n_, x); sys.modules["mathutils." + n_] = x
import pieces_fus_porte_pilote as PP
# demande faite a leur auteur le 25/12 a 7 h : derriere la joue de la casquette (photos D et A), l'habillage doit etre moins saillant. Table : abscisse s de leur contour, facteur sur la profondeur au-dela de -.88
BAISSE = ([90.0, 91.0, 92.5, 93.5, 94.5, 95.5, 96.2, 97.0, 98.0, 99.5, 101.0], [1, .97, .80, .645, .545, .455, .475, .60, .765, .935, 1])
if "sans_baisse" not in sys.argv and not hasattr(PP, "derriere_casquette"):
    from scipy.interpolate import PchipInterpolator as _Pc
    _m = _Pc(*np.array(BAISSE)); _h, _r = PP.habit, PP.retour
    def habit_(s): PP._s = np.asarray(s, float); return _h(s)
    def retour_(P, y): R = _r(P, y); m = _m(np.clip(PP._s if len(PP._s) == len(R) else np.full(len(R), 0.0), 90.0, 101.0)); m = np.where((PP._s % PP.TOUR > 90) & (PP._s % PP.TOUR < 101), _m(np.clip(PP._s % PP.TOUR, 90, 101)), 1.0) if len(PP._s) == len(R) else np.ones(len(R)); R[..., 1] = -.88 + (R[..., 1] + .88) * m[:, None]; return R
    PP.habit, PP.retour = habit_, retour_; print("habillage abaisse derriere la casquette (demande)")
sys.argv = [a for a in sys.argv if a != "sans_baisse"]
def tri(p):
    V = np.asarray(p.v, float); T = []
    for f in p.f:
        for i in range(1, len(f) - 1): T.append((f[0], f[i], f[i + 1]))
    return V, np.array(T, np.int32)
o = {}; quoi = dict(cadre=PP.cadre, habillage=PP.habillage, seuil=PP.seuil, caisson=PP.caisson, charnieres=PP.charnieres, details_cadre=PP.details_cadre, tole=PP.porte_tole)
for k in (sys.argv[1:] or list(quoi)):
    t = time.time()
    try: L = quoi[k]()
    except Exception as e: print(k, "ECHEC", type(e).__name__, e); continue
    for d in L:
        p = d["p"]
        if not hasattr(p, "f"): print("   ", d["nom"], "pas une Piece :", type(p)); continue
        V, T = tri(p); n = d["nom"]; o[n + "|v"], o[n + "|t"], o[n + "|m"] = V, T, np.array(p.m)[np.repeat(np.arange(len(p.f)), [max(len(f) - 2, 0) for f in p.f])]; print("  %-22s %-14s %6d tri  x %6.2f/%6.2f  y %6.2f/%6.2f  a %7.2f/%7.2f" % (n, d["os_"], len(T), *np.stack([V.min(0), V.max(0)], 1).ravel()))
    print(k, "%.1f s" % (time.time() - t), flush=True)
np.savez_compressed("porte_refonte.npz", **o)
# levre de l'habillage : pour 1 600 places le long du contour, point de peau et section (e, d) retournee ; la coque passe dessous
s = np.linspace(PP.S0, PP.S0 + PP.TOUR, 1601)[:-1]; q = PP.au(s)[0]; P = PP.K.point(q); y = P[:, 1]; H_ = PP.retour(PP.habit(s), y); H_[..., 1] = PP.repli_(s[:, None], H_[..., 1]) if hasattr(PP, "repli_") else H_[..., 1]; np.savez_compressed("levre_porte.npz", s=s, P=P, prof=H_, tour=PP.TOUR, w=PP.K.point(q + .1 * PP.au(s)[1]) - P); print("levre", H_.shape, "tour %.2f" % PP.TOUR)
