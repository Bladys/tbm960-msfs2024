# -*- coding: utf-8 -*-
"""BROUILLON, JAMAIS LANCE (ecrit au moment de la pause du 24/12, 23 h 40) et pas encore branche dans construit.peau().
Forme basse des volants, derniere etape : diagonale la mieux placee pour chaque quadrangle, puis quadrangles coupes en quatre la seulement ou la forme haute s'ecarte le plus
(tete des cornes), et ajustement aux moindres carres. raffine.py <triangles a ajouter par moitie>. Lit travail/grille_bas.npz, ecrit travail/peau_bas.npz (moitie x > 0, a faire lire par construit.peau)."""
import sys; import numpy as np, os
from epouse import *
CIBLE = int(sys.argv[1]) if len(sys.argv) > 1 else 220
g = dict(np.load(f)); A, pil, nez = (g[k].astype(float) for k in ("A", "pil", "nez")); ic, ib = int(g["ic"]), int(g["ib"]); V, F, ia, ip, iz = indices(A, pil, nez); m, n = ia.shape; h = pil.shape[1] - 1; mp = pil.shape[0]
M_, I_ = [], []
for i in range(m - 1): z = 0 if i < ic else 1 if i < ib else 2; M_ += [z] * n; I_ += [z if z < 2 else 1] * n
M_ += [2] * (2 * (mp - 1) * h); I_ += [3] * ((mp - 1) * h) + [4] * ((mp - 1) * h); M_, I_ = np.array(M_), np.array(I_); fente = {tuple(sorted((int(ia[i, 30]), int(ia[i + 1, 30])))) for i in range(m - 1)}; gele = np.zeros(len(F), bool); gele[:n] = True
P, N = hautes(); r = np.random.default_rng(5); q = r.permutation(len(P))[:120000]; P, N = P[q], N[q]; arbre_h = cKDTree(P)
Fs = [tuple(int(x) for x in t) for t in F]
def triangles(Fs):
    T, O = [], []
    for k, t in enumerate(Fs):
        for i in range(1, len(t) - 1): T.append((t[0], t[i], t[i + 1])); O.append(k)
    return np.array(T), np.array(O)
def mesure(V, Fs):
    T, O = triangles(Fs); K, W, d, nt, b = proche(P, V, T); ok = (np.abs(np.einsum("ij,ij->i", nt, N)) > .5) & (b < 1.8) & (np.abs(np.abs(d) - b) < .35); s = np.sign(np.einsum("ij,ij->i", nt, N)[ok].mean()); return T, O, K, W, d * s, nt, ok, s
def dit(nom, V, Fs):
    T, O, K, W, d, nt, ok, s = mesure(V, Fs); x = np.abs(d[ok]); print("%-22s %5d faces, %5d triangles : rms %.3f, 95 %% %.2f, 99 %% %.2f, 99,9 %% %.2f, max %.2f mm" % (nom, len(Fs), len(T), d[ok].std(), *np.percentile(x, (95, 99, 99.9)), x.max())); return T, O, K, W, d, nt, ok, s
def diagonales(V, Fs):
    """garde, pour chaque quadrangle, la diagonale dont les deux triangles passent le plus pres de la forme haute (la diagonale va du premier au troisieme sommet)"""
    alt = [t[1:] + t[:1] if len(t) == 4 else t for t in Fs]; E = []
    for X in (Fs, alt): T, O, K, W, d, nt, ok, s = mesure(V, X); e = np.zeros(len(Fs)); np.add.at(e, O[K[ok]], d[ok] ** 2); E.append(e)
    ch = E[1] < .97 * E[0]; print("diagonales tournees : %d sur %d" % (ch.sum(), len(Fs))); return [b if c else a for a, b, c in zip(Fs, alt, ch)]
def ajuste(V, Fs, tours=3, raide=5., borne=.5):
    n0 = n; nv = len(V); E = {tuple(sorted((t[i], t[(i + 1) % len(t)]))) for t in Fs for i in range(len(t))}; E = np.array(sorted(E)); Gr = coo_matrix((np.r_[np.ones(len(E)), -np.ones(len(E))], (np.r_[np.arange(len(E)), np.arange(len(E))], np.r_[E[:, 0], E[:, 1]])), shape=(len(E), nv)).tocsr(); tot = np.zeros(nv); T, O, K, W, d, nt, ok, s = mesure(V, Fs)
    for _ in range(tours):
        tn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) * s; vn = np.zeros_like(V); [np.add.at(vn, T[:, k], tn) for k in range(3)]; vn[:n0, 0] = 0; vn = norm(vn); i = np.repeat(np.arange(ok.sum()), 3); w = (W[ok] * np.einsum("ijk,ik->ij", vn[T[K[ok]]], norm(tn)[K[ok]])).ravel(); X = coo_matrix((w, (i, T[K[ok]].ravel())), shape=(ok.sum(), nv)).tocsr(); H = (X.T @ X + 6. * identity(nv) + raide * (Gr.T @ Gr)).tocsc(); o = spsolve(H, X.T @ np.clip(d[ok], -.6, .6) - raide * (Gr.T @ (Gr @ tot))); o = np.clip(tot + o, -borne, borne) - tot; tot += o; V = V + vn * o[:, None]; T, O, K, W, d, nt, ok, s = mesure(V, Fs)
    return V
def colle(p):
    """pose un point sur la forme haute"""
    _, k = arbre_h.query(p); return p + ((P[k] - p) @ N[k]) * N[k]
def coupe(V, Fs, M_, I_, gele, S, fente):
    """coupe en quatre les faces S ; les voisines recoivent un, deux ou trois points au milieu de leurs bords : aucun point pose au milieu d'une arete"""
    S = set(S); ar = lambda a, b: (a, b) if a < b else (b, a)
    while True:
        E = {ar(Fs[k][i], Fs[k][(i + 1) % 4]) for k in S for i in range(4)}; plus = [k for k, t in enumerate(Fs) if k not in S and len(t) == 4 and not gele[k] and sum(ar(t[i], t[(i + 1) % 4]) in E for i in range(4)) >= 3]
        if not plus: break
        S |= set(plus)
    V = list(V); mil = {}
    for e in sorted(E): mil[e] = len(V); V.append(colle((V[e[0]] + V[e[1]]) / 2))
    X, Mx, Ix, Gx = [], [], [], []
    for k, t in enumerate(Fs):
        z = [mil.get(ar(t[i], t[(i + 1) % len(t)])) for i in range(len(t))]; c = [i for i, q in enumerate(z) if q is not None]
        if k in S: o = len(V); V.append(colle(sum(V[i] for i in t) / 4)); R_ = [(t[i], z[i], o, z[i - 1]) for i in range(4)]
        elif not c: R_ = [t]
        elif len(t) == 3: raise SystemExit("triangle a couper")
        else:
            i = c[0]
            if len(c) == 2 and c[1] - c[0] == 3: i = c[1]
            a, b, q, d_ = (t[(i + j) % 4] for j in range(4)); z = [z[(i + j) % 4] for j in range(4)]
            if len(c) == 1: R_ = [(z[0], b, q), (z[0], q, d_), (z[0], d_, a)]
            elif z[2] is not None: R_ = [(a, z[0], z[2], d_), (z[0], b, q, z[2])]
            else: R_ = [(z[0], b, z[1]), (a, z[0], z[1], d_), (z[1], q, d_)]
        X += R_; Mx += [M_[k]] * len(R_); Ix += [I_[k]] * len(R_); Gx += [gele[k]] * len(R_)
    fe = set()
    for e in fente: (fe.update({ar(e[0], mil[e]), ar(mil[e], e[1])}) if e in mil else fe.add(e))
    return np.array(V), X, np.array(Mx), np.array(Ix), np.array(Gx), fe
if __name__ == "__main__":
    dit("depart", V, Fs); Fs = diagonales(V, Fs); V = ajuste(V, Fs); T, O, K, W, d, nt, ok, s = dit("diagonales choisies", V, Fs); base = len(T)
    e = np.zeros(len(Fs)); x = np.abs(d[ok]); k = O[K[ok]]; np.maximum.at(e, k, x); s2 = np.zeros(len(Fs)); c2 = np.zeros(len(Fs)); np.add.at(s2, k, x * x); np.add.at(c2, k, 1); note = np.sqrt(s2 / np.maximum(c2, 1)) + .35 * e; note[gele] = 0; note[(M_ == 1)] *= .8; ordre = np.argsort(-note); a, b = 0, 400
    while b - a > 1:                                      # le plus de faces coupees sans depasser le compte
        c = (a + b) // 2; X = coupe(V, Fs, M_, I_, gele, ordre[:c].tolist(), fente); a, b = (c, b) if len(triangles(X[1])[0]) - base <= CIBLE else (a, c)
    V, Fs, M_, I_, gele, fente = coupe(V, Fs, M_, I_, gele, ordre[:a].tolist(), fente); print("faces coupees :", a, "; seuil", round(float(note[ordre[a]]), 3)); dit("coupees", V, Fs); V = ajuste(V, Fs, 3, 3., .6); Fs = diagonales(V, Fs); V = ajuste(V, Fs, 2, 3., .4); dit("fin", V, Fs)
    Q = np.array([t if len(t) == 4 else t + (-1,) for t in Fs]); np.savez_compressed(V_ + "travail/peau_bas.neuf.npz", V=V.astype(np.float32), F=Q, M=M_, I=I_, fente=np.array(sorted(fente)), n=n); os.replace(V_ + "travail/peau_bas.neuf.npz", V_ + "travail/peau_bas.npz")
