# -*- coding: utf-8 -*-
"""Une piece est-elle prise par sa boite (et non par ses faces) ?  python boite_clic.py "pose ..." NOEUD part x,y [x,y ...]
   part = 0 a 1 : avancement de l'animation du noeud (1 = derniere cle)."""
import sys, numpy as np
sys.path.insert(0, "cockpit_d/jeu"); import vise_cockpit as v
j, b, N = v.j, v.b, v.N
def lit(a):
    ac, bv, o = v.brut(a); n = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[ac["type"]]; st = bv.get("byteStride", 4 * n)
    return np.lib.stride_tricks.as_strided(np.frombuffer(b, np.uint8, offset=o)[: st * (ac["count"] - 1) + 4 * n], (ac["count"], 4 * n), (st, 1)).copy().view("<f4").reshape(-1, n).astype(float)
def pose_noeud(i, part):
    n = dict(N[i])
    for a in j["animations"]:
        for c in a["channels"]:
            if c["target"]["node"] == i:
                s = a["samplers"][c["sampler"]]; t, w = lit(s["input"])[:, 0], lit(s["output"]); x = t[0] + part * (t[-1] - t[0]); q = np.array([np.interp(x, t, w[:, k]) for k in range(w.shape[1])])
                if c["target"]["path"] == "rotation": q /= np.linalg.norm(q)
                n[c["target"]["path"]] = list(q)
    return v.monde(v.pere[i]) @ v.loc(n)
def dans(P, q):   # point dans l'enveloppe convexe 2D
    from scipy.spatial import ConvexHull; h = ConvexHull(P); return bool(np.all(h.equations[:, :2] @ q + h.equations[:, 2] <= 1e-9))
if __name__ == "__main__":
    C, f, fov, r_ = v.camera([sys.argv[1]]); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f); F = v.Hy / 2 / np.tan(np.radians(fov) / 2); dec = np.array([0, 0, -1.10])
    ecran = lambda P: np.stack([v.Lx / 2 + F * ((P + dec - C) @ r) / ((P + dec - C) @ f), v.Hy / 2 - F * ((P + dec - C) @ u) / ((P + dec - C) @ f)], 1)
    k = v.nom[sys.argv[2]]; M = pose_noeud(k, float(sys.argv[3])); X = np.concatenate([v.sommets(p) for p in j["meshes"][N[k]["mesh"]]["primitives"]]); T = []
    mn, mx = X.min(0), X.max(0); K = np.array([[a, b_, c] for a in (mn[0], mx[0]) for b_ in (mn[1], mx[1]) for c in (mn[2], mx[2])]); K = ecran(K @ M[:3, :3].T + M[:3, 3])
    for p in j["meshes"][N[k]["mesh"]]["primitives"]:
        ac, bv, o = v.brut(p["indices"]); I = np.frombuffer(b, {5123: "<u2", 5125: "<u4"}[ac["componentType"]], ac["count"], o).reshape(-1, 3); T.append(ecran(v.sommets(p) @ M[:3, :3].T + M[:3, 3])[I])
    T = np.concatenate(T); W = ecran(X @ M[:3, :3].T + M[:3, 3]); print(sys.argv[2], "ecran x %.0f a %.0f, y %.0f a %.0f" % (W[:, 0].min(), W[:, 0].max(), W[:, 1].min(), W[:, 1].max()))
    for a in sys.argv[4:]:
        q = np.array([float(t) for t in a.split(",")]); A, B_, C_ = T[:, 0], T[:, 1], T[:, 2]; cr = lambda a, b, c: (b[:, 0] - a[:, 0]) * (c[1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[0] - a[:, 0])
        s = np.stack([cr(A, B_, q), cr(B_, C_, q), cr(C_, A, q)]); tri = bool(np.any(np.all(s >= 0, 0) | np.all(s <= 0, 0))); print("  point", a, "| dans la boite :", dans(K, q), "| sur une face :", tri, "| dans l'enveloppe :", dans(W, q))
