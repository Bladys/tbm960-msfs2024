# -*- coding: utf-8 -*-
"""visible.py [ox,oy,oa] : part de chaque piece voisine cachee par la coque depuis l'oeil (forme basse, voisins.npz)"""
import sys, numpy as np
from croise import coque
def bloque(O, P, T, bloc=600):
    """rayons O->P coupes par les triangles T avant P"""
    r = np.zeros(len(P), bool); a, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    # tri angulaire : on ne garde que les triangles dans le cone des points
    for i in range(0, len(P), 200):
        Q = P[i:i + 200]; d = Q - O; D = d.mean(0); L = np.linalg.norm(D); D /= L; h = d / np.linalg.norm(d, axis=1)[:, None]; cm = (h @ D).min(); v = T - O; n = np.linalg.norm(v, axis=2); c = (v @ D) / n; g = (c.max(1) > cm - .25) & (n.min(1) < np.linalg.norm(d, axis=1).max() + .1); A, E1, E2 = a[g], e1[g], e2[g]
        if not len(A): continue
        p = np.cross(d[:, None], E2[None]); det = (E1[None] * p).sum(2); ok = np.abs(det) > 1e-12; de = np.where(ok, det, 1); s = O - A; u = (s[None] * p).sum(2) / de; q = np.cross(s, E1); w = (d[:, None] * q[None]).sum(2) / de; t = (E2 * q).sum(1)[None] / de; r[i:i + 200] = (ok & (u > 0) & (w > 0) & (u + w < 1) & (t > .02) & (t < 1 - 2e-3)).any(1)
    return r
def points(T, O, n=160, rng=np.random.default_rng(1)):
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(N, axis=1); g = ((O - T[:, 0]) * N).sum(1) > 0; T, A = T[g], A[g]
    if not len(T) or A.sum() < 1e-9: return np.zeros((0, 3))
    k = rng.choice(len(T), n, p=A / A.sum()); r1, r2 = np.sqrt(rng.random(n)), rng.random(n); t = T[k]; return t[:, 0] * (1 - r1)[:, None] + t[:, 1] * (r1 * (1 - r2))[:, None] + t[:, 2] * (r1 * r2)[:, None]
if __name__ == "__main__":
    yeux = [[float(x) for x in a.split(",")] for a in sys.argv[1:] if "," in a] or [[11.4, 25.2, -135], [12.6, 22.3, -142.5]]; C = coque("b"); K = np.concatenate(list(C.values())); z = np.load("voisins.npz"); Z = [k[:-2] for k in z.files if k.endswith("|v")]; V = {zo: (z[zo + "|v"], z[zo + "|t"], z[zo + "|n"]) for zo in Z}; tout = np.concatenate([v[t] for v, t, n in V.values()])
    for O in yeux:
        O = np.array(O); print("oeil", O); R = []
        for zo, (v, t, n) in V.items():
            for nom in np.unique(n):
                P = points(v[t[n == nom]], O)
                if not len(P): continue
                b = bloque(O, P, K)
                if b.mean() < .02: continue
                libre = ~bloque(O, P, tout) if len(P) else b; f = (b & libre).sum() / max(1, libre.sum()); R.append((f, zo, nom, b.mean(), libre.mean()))
        for f, zo, nom, b, l in sorted(R, reverse=True):
            if f > .03: q = np.unique([k[0] + "/" + k[1] for k, T in C.items() if bloque(O, points(V[zo][0][V[zo][1][V[zo][2] == nom]], O, 60), T).any()]); print("  %-14s %-26s cache par la coque %3.0f %%  (visible sans elle %3.0f %%)  %s" % (zo, nom, 100 * f, 100 * l, " ".join(q)[:110]))
