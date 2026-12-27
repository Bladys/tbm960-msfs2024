# -*- coding: utf-8 -*-
"""raffine.py : ajoute des points a la forme basse la ou elle s'ecarte trop de la vraie surface. Une arete coupee l'est chez toutes les nappes qui la partagent, et de la meme facon a gauche et a droite : ni fente, ni point au milieu d'une arete voisine.
raffine.tout(tol) remplit n.fine = (sommets, faces a quatre indices, indice de la maille d'origine) pour chaque nappe."""
import numpy as np, noyau
from noyau import paires
MM = 1 / 25.4
LARGE = ("COQ_PIEDS", "COQ_PLANCHER", "COQ_CLOISON", "DIV_004_FIXE"); JAMAIS = ("COQ_ARRIERE", "COQ_CLOISON")
FIN_ = dict(casquette=.75, vitre_d=.9, entourage_porte=.9, pb=.9)      # nappes dont le bord se decoupe sur le ciel : tolerance reduite
def poids(n): return 1e9 if n.noeud.startswith(JAMAIS) else (3.0 if n.noeud.startswith(LARGE) else FIN_.get((n.sym or n.ile).replace("_M", ""), 1.0))
def cle(P): P = np.asarray(P, float) * [1, 1, 1]; return np.stack([np.round(np.abs(P[..., 0]) * 500), np.round(P[..., 1] * 500), np.round(P[..., 2] * 500)], -1).astype(np.int64)
def aire_ang(A, B, C):
    """plus petit angle du triangle"""
    a, b, c = np.linalg.norm(B - C), np.linalg.norm(C - A), np.linalg.norm(A - B); s = np.linalg.norm(np.cross(B - A, C - A)); return s / max(a * b, b * c, c * a, 1e-15)
def decoupe(L, P):
    """triangulation d'un petit contour convexe : le plus petit angle le plus grand possible"""
    n = len(L); from functools import lru_cache
    @lru_cache(None)
    def t(i, j):
        if j - i < 2: return 9.0, ()
        best = (-1.0, ())
        for k in range(i + 1, j):
            q = aire_ang(P[L[i]], P[L[k]], P[L[j]]); a, b = t(i, k), t(k, j); m = min(q, a[0], b[0])
            if m > best[0]: best = (m, a[1] + b[1] + ((L[i], L[k], L[j], L[j]),))
        return best
    return list(t(0, n - 1)[1])
class Etat:
    def __init__(self, n):
        self.n = n; U, V = n.stations(False); self.uv = np.stack(np.meshgrid(U, V, indexing="ij"), -1).reshape(-1, 2); self.P = n.f(U, V).reshape(-1, 3); r = n.ret; n.ret = False; self.F = [tuple(q) for q in n.quads(U, V).tolist()]; n.ret = r; self.src = list(range(len(self.F))); self.w = poids(n)
        rel = getattr(n, "relief", ()); self.fixe = any(ou == "tout" for _, ou in rel) or self.w > 1e8
        if any(ou == "tout" for _, ou in rel): self.P = n.surface(U, V, False).reshape(-1, 3)
    def aretes(self):
        E = {}
        for q in self.F:
            for a, b in zip(q, q[1:] + q[:1]):
                if a != b: E[(min(a, b), max(a, b))] = 1
        return np.array(list(E), int)
def tout(tol=.6, maxi=38500, tours=4):
    """tol en mm"""
    N = [n for n in noyau.NAPPES if not getattr(n, "haut_seul", False)]; R = [Etat(n) for n in N if hasattr(n, "f")]; fige = set()
    for n in N:
        if not hasattr(n, "f"):
            v, q = n.maille(); k = cle(v)
            for f in q.tolist():
                for a, b in zip(f, f[1:] + f[:1]): fige.add(tuple(sorted((tuple(k[a]), tuple(k[b])))))
    for s in R:
        if s.fixe and not s.n.noeud.startswith("COQ_ARRIERE"):
            k = cle(s.P)
            for a, b in s.aretes(): fige.add(tuple(sorted((tuple(k[a]), tuple(k[b])))))
    nb = lambda: sum(1 if len(set(q)) < 4 else 2 for s in R for q in s.F) + sum(n.tris for n in N if not hasattr(n, "f"))
    for tour in range(tours):
        M = {}; D = []
        for s in R:
            E = s.aretes(); k = cle(s.P); uv = (s.uv[E[:, 0]] + s.uv[E[:, 1]]) / 2; m = (s.P[E[:, 0]] + s.P[E[:, 1]]) / 2; l = np.linalg.norm(s.P[E[:, 0]] - s.P[E[:, 1]], axis=1)
            X = m.copy() if s.fixe else np.concatenate([s.n.f(*[np.unique(uv[g, c]) for c in (0, 1)])[np.searchsorted(np.unique(uv[g, 0]), uv[g, 0]), np.searchsorted(np.unique(uv[g, 1]), uv[g, 1])] for g in [np.arange(len(E))]]); d = np.linalg.norm(X - m, axis=1) * 25.4 / s.w; d[l < .10] = 0      # rien sous 2,5 mm
            K = [tuple(sorted((tuple(k[a]), tuple(k[b])))) for a, b in E]; D.append((E, K, X, d))
            for q, x, dd in zip(K, X, d):
                if q in fige: continue
                if dd > tol and q not in M: M[q] = np.r_[abs(x[0]), x[1:]]
        if not M: break
        # l'arete d'en face suit quand elle est presque aussi courbe : moins de triangles isoles
        for s, (E, K, X, d) in zip(R, D):
            idx = {tuple(e): i for i, e in enumerate(E.tolist())}
            for q in s.F:
                if len(set(q)) < 4: continue
                e = [idx[tuple(sorted((q[i], q[(i + 1) % 4])))] for i in range(4)]
                for i in range(4):
                    a, b = e[i], e[(i + 2) % 4]
                    if K[a] in M and K[b] not in M and K[b] not in fige and d[b] > .40 * tol: M[K[b]] = np.r_[abs(X[b][0]), X[b][1:]]
        for s, (E, K, X, d) in zip(R, D):
            mid = {}; P, uv = list(s.P), list(s.uv)
            for (a, b), q, x in zip(E.tolist(), K, X):
                if q in M: c = M[q].copy(); c[0] = np.copysign(c[0], s.P[a][0] + s.P[b][0]); mid[(a, b)] = len(P); P.append(c); uv.append((s.uv[a] + s.uv[b]) / 2)
            F, src = [], []; Pa = P
            for q, z in zip(s.F, s.src):
                c = [q[i] for i in range(4) if q[i] != q[i - 1]]; n_ = len(c); m = [mid.get(tuple(sorted((c[i], c[(i + 1) % n_])))) for i in range(n_)]; k = sum(x is not None for x in m)
                if k == 0: G = [q]
                elif n_ == 4 and k == 2 and m[0] is not None and m[2] is not None: G = [(c[0], m[0], m[2], c[3]), (m[0], c[1], c[2], m[2])]
                elif n_ == 4 and k == 2 and m[1] is not None and m[3] is not None: G = [(c[0], c[1], m[1], m[3]), (m[3], m[1], c[2], c[3])]
                elif n_ == 4 and k == 4: g = len(P); w = sum(s.uv[i] for i in c) / 4; P.append(s.n.f(np.array([w[0], w[0] + 1e-7]), np.array([w[1], w[1] + 1e-7]))[0, 0]); uv.append(w); G = [(c[0], m[0], g, m[3]), (m[0], c[1], m[1], g), (g, m[1], c[2], m[2]), (m[3], g, m[2], c[3])]
                elif n_ == 3 and k == 3: G = [(c[0], m[0], m[2], m[2]), (m[0], c[1], m[1], m[1]), (m[2], m[1], c[2], c[2]), (m[0], m[1], m[2], m[2])]
                else:
                    L = []
                    for i in range(n_): L += [c[i]] + ([m[i]] if m[i] is not None else [])
                    r = int(np.argmin([1 if x in mid.values() else 0 for x in L])) if False else 0; L = tuple(L[r:] + L[:r]); G = decoupe(L, Pa)
                F += G; src += [z] * len(G)
            s.P, s.uv, s.F, s.src = np.array(P), np.array(uv), F, src
        print("  tour %d : %d aretes coupees, %d triangles" % (tour + 1, len(M), nb()))
    for s in R: q = np.array(s.F, int).reshape(-1, 4); s.n.fine = (s.P, q[:, ::-1] if s.n.ret else q, np.array(s.src, int))
    t = nb(); print("affinage a %.2f mm : %d triangles" % (tol, t)); return t
