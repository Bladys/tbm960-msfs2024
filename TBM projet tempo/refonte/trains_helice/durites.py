# -*- coding: utf-8 -*-
"""Tuyaux, fils et durites : trouve les pieces longues et fines, leurs deux bouts, et la distance de chaque bout au triangle le plus proche d'une AUTRE piece."""
from composantes import *
def pt_tri(p, A, B, C):
    """distance du point p aux triangles (A,B,C) (vectorise, Ericson)"""
    ab, ac, ap = B - A, C - A, p - A; d1 = (ab * ap).sum(1); d2 = (ac * ap).sum(1); bp = p - B; d3 = (ab * bp).sum(1); d4 = (ac * bp).sum(1); cp = p - C; d5 = (ab * cp).sum(1); d6 = (ac * cp).sum(1)
    va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2; q = np.empty_like(A); fait = np.zeros(len(A), bool); e = 1e-30
    def met(m, v): m = m & ~fait; q[m] = v[m]; fait[m] = True
    met((d1 <= 0) & (d2 <= 0), A); met((d3 >= 0) & (d4 <= d3), B); met((vc <= 0) & (d1 >= 0) & (d3 <= 0), A + (d1 / (d1 - d3 + e))[:, None] * ab); met((d6 >= 0) & (d5 <= d6), C)
    met((vb <= 0) & (d2 >= 0) & (d6 <= 0), A + (d2 / (d2 - d6 + e))[:, None] * ac); met((va <= 0) & (d4 - d3 >= 0) & (d5 - d6 >= 0), B + ((d4 - d3) / ((d4 - d3) + (d5 - d6) + e))[:, None] * (C - B))
    dn = 1 / (va + vb + vc + e); met(np.ones(len(A), bool), A + (vb * dn)[:, None] * ab + (vc * dn)[:, None] * ac); return np.linalg.norm(q - p, axis=1)
def tuyaux(L, lmin=.03, rap=6.):
    R = []
    for k, c in enumerate(L):
        if len(c["T"]) < 12: continue
        t = c["V"].max(0) - c["V"].min(0)
        if np.linalg.norm(t) < lmin: continue
        A, W = aire(c), volume(c)
        G, i, j, d = geodesique(c); Lg = d[j]
        if not np.isfinite(Lg): continue
        r = A / (2 * np.pi * Lg)                 # rayon equivalent
        if Lg / (2 * r) < rap: continue
        R.append((k, Lg, r, i, j, d, G))
    return R
def bouts(c, i, j, d, r):
    """centres et directions des deux bouts : sommets a moins de 1,2 rayon du bout"""
    V = c["V"]; Lg = d[j]; O = []
    for s, x in ((i, d), (j, Lg - d)):
        p = V[x < max(1.6 * r, .0015)]; q = V[(x > 3 * r) & (x < 6 * r)]; a = V[s] if not len(p) else p.mean(0); u = a - (q.mean(0) if len(q) else V.mean(0)); O.append((a, u / (np.linalg.norm(u) + 1e-12), p if len(p) else V[[s]]))
    return O
class Voisins:
    def __init__(self, L):
        self.L = L; self.A = np.concatenate([c["V"][c["T"]] for c in L]); self.k = np.concatenate([np.full(len(c["T"]), i) for i, c in enumerate(L)]); self.lo, self.hi = self.A.min(1), self.A.max(1)
    def proche(self, pts, saute, marge=.08):
        lo, hi = pts.min(0) - marge, pts.max(0) + marge; g = ((self.lo <= hi) & (self.hi >= lo)).all(1) & ~np.isin(self.k, saute); T = self.A[g]
        if not len(T): return marge, None
        best = (9., None); kk = self.k[g]
        for p in pts:
            x = pt_tri(p, T[:, 0], T[:, 1], T[:, 2]); m = int(x.argmin())
            if x[m] < best[0]: best = (float(x[m]), int(kk[m]))
        return best
def analyse(modules, voisins=(), temps=None, seuil=.0015, garde=None, detail=False):
    L = []; 
    for m in modules: L += composantes(m, (temps or {}).get(m))
    n0 = len(L)
    for m in voisins: L += composantes(m, (temps or {}).get(m))
    V = Voisins(L); R = tuyaux(L[:n0]); print("%s : %d pieces, %d tuyaux ou fils" % (modules, n0, len(R))); mauvais = []
    for k, Lg, r, i, j, d, G in sorted(R, key=lambda e: -e[1]):
        c = L[k]
        if garde and not garde(c): continue
        O = bouts(c, i, j, d, r); S = []
        for a, u, p in O:
            idx = np.linspace(0, len(p) - 1, min(len(p), 14)).astype(int); q = np.concatenate([p[idx], a[None]]); dist, kv = V.proche(q, [k]); S.append((dist, kv, a, u))
        libre = [s for s in S if s[0] > seuil]
        t = "  %-26s L %4.0f mm  d %4.1f mm  %5d t  " % (c["noeud"].replace("_MESH", "")[:26], 1e3 * Lg, 2e3 * r, len(c["T"])) + " | ".join("(%.3f %.3f %.3f) a %5.1f mm de %s" % (*s[2], 1e3 * s[0], "RIEN" if s[1] is None else L[s[1]]["noeud"].replace("_MESH", "") + "#%dt" % len(L[s[1]]["T"])) for s in S)
        if libre: mauvais.append((c, Lg, r, S)); print("LIBRE" + t)
        elif detail: print("     " + t)
    print("bouts a plus de %.1f mm de toute piece : %d tuyaux" % (1e3 * seuil, len(mauvais))); return L, R, mauvais
if __name__ == "__main__":
    analyse(["TRAIN"], ["CAPOT"], detail=True)
