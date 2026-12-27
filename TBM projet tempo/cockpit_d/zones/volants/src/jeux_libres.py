# -*- coding: utf-8 -*-
"""Distance libre (mm) entre les pieces mobiles des volants et du palonnier et tout le reste du poste, butees combinees comprises. Sans Blender : formes de l'essai a sec contre le dernier export du socle.
jeux_libres.py [pas mm]"""
import sys, json, pickle, math, time; import numpy as np; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"); import repere as RP
from scipy.spatial import cKDTree
V = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/"; sys.path.insert(0, V + "src"); from cotes import *
pas = float(sys.argv[1]) if len(sys.argv) > 1 else 1.5
def gltf(f):
    j = json.load(open(f + ".gltf")); b = np.fromfile(f + ".bin", np.uint8); T = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8, 5120: np.int8, 5122: np.int16}; K = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
    def acc(i): a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); n = K[a["type"]]; t = T[a["componentType"]]; s = v.get("byteStride", 0) or n * t().itemsize; return np.lib.stride_tricks.as_strided(b[o:].view(np.uint8), (a["count"], n * t().itemsize), (s, 1)).copy().view(t).reshape(a["count"], n)
    N = j["nodes"]; P = {c: i for i, n in enumerate(N) for c in n.get("children", [])}; R_ = {}
    for i, n in enumerate(N):
        if "mesh" not in n: continue
        t, k = np.zeros(3), i
        while k is not None: t = t + np.array(N[k].get("translation", (0, 0, 0))); k = P.get(k)
        vs, fs, o = [], [], 0
        for p in j["meshes"][n["mesh"]]["primitives"]: v = acc(p["attributes"]["POSITION"]).astype(float); vs.append(v); fs.append(acc(p["indices"]).reshape(-1, 3).astype(np.int64) + o); o += len(v)
        R_[n["name"]] = (np.vstack(vs) + t, np.vstack(fs), t)
    return R_
def seme(A, pas, g):
    """points repartis sur des triangles A[n,3,3], un tous les pas mm environ"""
    s = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1) / 2; k = np.ceil(s / (pas * pas) * 1.6).astype(int) + 1; i = np.repeat(np.arange(len(A)), k); w = g.dirichlet((1, 1, 1), len(i)); return np.einsum("nk,nkc->nc", w, A[i])
g = np.random.default_rng(3); J = gltf("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle/jeu/model/TBM960_COCKPIT_LOD0"); H0 = np.array([XV, YV, AV]) * 25.4; B2J = np.array([[1., 0, 0], [0, 0, 1], [0, -1, 0]]); E_ = np.array([B2J @ RP.h_vers_blender(q) for q in (np.zeros(3), *np.eye(3))]); L_ = np.linalg.inv((E_[1:] - E_[0]).T) * 25.4; vers_h = lambda v: (v - E_[0]) @ L_.T
voisins = {n: (vers_h(v), f) for n, (v, f, _) in J.items() if not n.startswith(("VOL_", "PAL_", "COCKPIT_VOLANTS", "HANDLING", "PANEL_COLL", "WINDSH", "COCKPIT_OCC"))}; print("voisins", len(voisins), {n: (np.round(v.min(0) / 25.4, 1).tolist(), np.round(v.max(0) / 25.4, 1).tolist()) for n, (v, f) in voisins.items() if n.startswith("COCKPIT")})
S = pickle.load(open(V + "travail/sec.pkl", "rb")); S = {n: (v, F, M) for (q, n), (v, F, M, m) in S.items() if q == "BAS"}
def tri(n): v, F, M = S[n]; P = (v @ M[:3, :3].T + M[:3, 3]) * 25.4; return P[np.array([(f[0], f[i], f[i + 1]) for f in F for i in range(1, len(f) - 1)])]
rot = lambda a, d: (lambda K, t: np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K)(np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]), math.radians(d))
AJ = pickle.load(open(V + "travail/sec_ajout.pkl", "rb")) if False else None
vol = [n for n in S if n.startswith("VOL_") and not n.endswith(("_FIXE", "_COLONNE"))]; vt = np.vstack([tri(n) for n in vol]); ct = tri("VOL_001_COLONNE"); X = seme(vt, pas, g); X0 = np.vstack([X]); print("points du volant", len(X))
def arbres(lo, hi):
    P, I, noms = [], [], []
    for n, (v, f) in voisins.items():
        A = v[f]; k = (A.max(1) > lo).all(1) & (A.min(1) < hi).all(1)
        if k.any():
            q = seme(A[k], pas, g); q = q[(q > lo).all(1) & (q < hi).all(1)]
            if len(q): P.append(q); I.append(np.full(len(q), len(noms))); noms.append(n)
    P = np.vstack(P); return cKDTree(P), np.concatenate(I), noms, P
R_ = {}
for k in (1, -1):
    t0 = time.time(); m = np.array([k, 1, 1.]); O = H0 * m; Y = X * m - O; lo = O - [235, 235, 235 + 0]; hi = O + [235, 235, 235]; A, I, noms, P = arbres(lo, hi); print("volant", "gauche" if k > 0 else "droit", len(P), "points voisins", len(noms), "pieces")
    for d in (-TIRE, -90, -45, 0, 28, POUSSE):
        for r in range(-75, 76, 15):
            Z = Y @ rot(AXE, r).T + O + AXE * d; q, i = A.query(Z, distance_upper_bound=14.0, workers=1); w = np.isfinite(q)
            for n in np.unique(I[i[w]]): e = I[i[w]] == n; j_ = np.argmin(q[w][e]); R_.setdefault((k, noms[n]), []).append((round(float(q[w][e][j_]), 1), d, r, (Z[w][e][j_] / 25.4).round(2).tolist()))
    print("  %.0f s" % (time.time() - t0))
for (k, n), L in sorted(R_.items(), key=lambda z: min(z[1])[0]): b = min(L); print("%+d %-24s plus petit jeu %5.1f mm : avance %d, roulis %d, en %s ; %d poses sous 14 mm, %d sous 3 mm" % (k, n, b[0], b[1], b[2], b[3], len(L), sum(x[0] < 3 for x in L)))
