# -*- coding: utf-8 -*-
"""croise.py (Python de l'atelier, sans Blender) : croisements entre deux lots de triangles (aretes de l'un a travers les faces de l'autre), pour verifier vite une retouche.
   croise(TA, TB) avec T = (n, 3, 3) dans le meme repere -> (nombre, points)."""
import sys
sys.dont_write_bytecode = True; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import numpy as np


def _perce(A, B, eps=1e-6):
    """Aretes des triangles A a travers les triangles B."""
    E = np.concatenate([A[:, [0, 1]], A[:, [1, 2]], A[:, [2, 0]]]); qui = np.tile(np.arange(len(A)), 3); lo, hi = E.min(1), E.max(1); bl, bh = B.min(1), B.max(1); g = (hi >= bl.min(0)).all(1) & (lo <= bh.max(0)).all(1); E, qui, lo, hi = E[g], qui[g], lo[g], hi[g]; Pts, Ia, Ib = [], [], []
    for i0 in range(0, len(E), 512):
        e, l, h = E[i0:i0 + 512], lo[i0:i0 + 512], hi[i0:i0 + 512]; ok = (h[:, None] >= bl[None]).all(2) & (l[:, None] <= bh[None]).all(2); i, j = np.nonzero(ok)
        if not len(i): continue
        o, d = e[i, 0], e[i, 1] - e[i, 0]; a, u, v = B[j, 0], B[j, 1] - B[j, 0], B[j, 2] - B[j, 0]; n = np.cross(u, v); den = (n * d).sum(1); k = np.abs(den) > 1e-12; t = np.where(k, (n * (a - o)).sum(1) / np.where(k, den, 1), -1); q = o + d * t[:, None] - a; uu, uv, vv, qu, qv = (u * u).sum(1), (u * v).sum(1), (v * v).sum(1), (q * u).sum(1), (q * v).sum(1); D = uu * vv - uv * uv; D = np.where(D > 1e-12, D, 1); s1, t1 = (vv * qu - uv * qv) / D, (uu * qv - uv * qu) / D
        r = k & (t > eps) & (t < 1 - eps) & (s1 > eps) & (t1 > eps) & (s1 + t1 < 1 - eps); Pts.append((q + a)[r]); Ia.append(qui[i0 + i[r]]); Ib.append(j[r])
    return (np.concatenate(Pts), np.concatenate(Ia), np.concatenate(Ib)) if Pts else (np.zeros((0, 3)), np.zeros(0, int), np.zeros(0, int))


def croise(A, B):
    A, B = np.asarray(A, float), np.asarray(B, float)
    if not len(A) or not len(B): return 0, np.zeros((0, 3))
    p, _, _ = _perce(A, B); q, _, _ = _perce(B, A); return len(p) + len(q), np.concatenate([p, q])


def triangles(lots):
    return np.array([l["v"][[f[0], f[i], f[i + 1]]] for l in lots for f in l["f"] for i in range(1, len(f) - 1)])


if __name__ == "__main__":
    import sans_blender, construire as K, itertools
    K.finitions(); L = {}
    for n in K.masques() + K.casque():
        for l in n.lots:
            for c in sorted(set(x.split("#")[0] for x in l["il"])): L.setdefault((n.nom, c), []).append({**l, "f": [f for f, x in zip(l["f"], l["il"]) if x.split("#")[0] == c]})
    T = {k: triangles(v) for k, v in L.items()}
    for a, b in itertools.combinations(T, 2):
        n, p = croise(T[a], T[b])
        if n: print("%-22s %-16s %-22s %-16s %4d  vers %s" % (a + b + (n, p.mean(0).round(1))))
