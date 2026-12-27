# -*- coding: utf-8 -*-
"""haut.py (Python de l'atelier, sans Blender) : forme haute du siege gauche. Le cuir et les sangles : meme nappe que la forme basse, au pas de 2 mm, soulevee par relief.py (mousse, plis, coutures en creux, joncs, ourlets). Les pieces dures : la piece elle-meme.
Ecrit travail/haut.npz (par noeud et panneau : sommets H gauche, quadrangles, normales) que monte_haut.py relit."""
import sys, time, re, math
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import sans_blender
import numpy as np
from noyau import *
import relief as RL, export_np as EX
T = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/travail/"
PORTE = dict(assise="SIE_005_01_ASSISE", dossier="SIE_005_01_DOSSIER", tete="SIE_005_01_DOSSIER", bras="SIE_006_01", sangles="SIE_013_01", harnais="SIE_013_01_HARNAIS")


def nappe(p, pas=2.0):
    """Grille serree d'un panneau : sommets, normales de la nappe et relief."""
    ch = RL.champ(p); tour = p.nom in ("tete_joue", "tete_bande"); t0, t1 = float(p.ts.min()), float(p.ts.max()); t1 = t0 + 1 if tour else t1; g = np.linspace(t0, t1, 400); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p.F(g, np.full(400, p.qs[-1])), axis=0), axis=1))]; L2 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p.F(g, np.full(400, p.qs[0])), axis=0), axis=1))]; L = np.maximum(L, L2) if L[-1] > 1 or L2[-1] > 1 else L; nt = max(3, int(L[-1] / pas) + 1); t = np.interp(np.linspace(0, L[-1], nt), L, g) if L[-1] > 1 else np.linspace(t0, t1, 60); nq = max(3, int(ch.d[:, -1].max() / pas) + 1); W = ch.d.mean(0); q = np.interp(np.linspace(0, W[-1], nq), W, ch.q); A, B = np.meshgrid(t, q, indexing="ij"); a, b = A.ravel(), B.ravel(); d = ch.lit(ch.d, a, b); s = ch.lit(ch.dt, a, b); P = p.F(a, b); N = u(np.asarray(p.N(a, b))); h = RL.fonction(p)(ch, a, b, d, s, 1 / pas).h; k = np.arange(nt * nq).reshape(nt, nq); f = np.stack([k[:-1, :-1], k[:-1, 1:], k[1:, 1:], k[1:, :-1]], -1).reshape(-1, 4); return P, N, h, f, nt, nq


def coud(L, pas=2.0):
    """Recoud les nappes sculptees : la ou deux bords partaient de la meme ligne, chacun est ramene au milieu des deux, en s'effacant sur 5 mm. L : [(P de base, D souleve, nt, nq)] ; rend les D corriges."""
    from scipy.spatial import cKDTree
    B = []
    for k, (P, D, nt, nq) in enumerate(L):
        g = np.arange(nt * nq).reshape(nt, nq)
        for bord, dedans in ((g[:, 0], g), (g[:, -1], g[:, ::-1]), (g[0], g.T), (g[-1], g[::-1].T)):
            if np.linalg.norm(np.diff(P[bord], axis=0), axis=1).sum() > 4: B.append((k, bord, dedans))
    dense = lambda X, m=12: np.vstack([X[:-1] + (X[1:] - X[:-1]) * a for a in np.arange(m)[:, None, None] / m] + [X[-1:]]); T_ = [(b[0], dense(L[b[0]][0][b[1]]), dense(L[b[0]][1][b[1]])) for b in B]; C = [(np.zeros_like(D), np.zeros(len(D))) for _, D, _, _ in L]; ecart = []
    for n, (k, bord, dedans) in enumerate(B):
        P, D = L[k][0][bord], L[k][1][bord]; best = np.full(len(bord), .35); but = D.copy()
        for m, (_, Bp, Bd) in enumerate(T_):
            if m == n: continue
            d, i = cKDTree(Bp).query(P); v = d < best; but[v] = (D[v] + Bd[i[v]]) / 2; best[v] = d[v]
        axe = (np.abs(P[:, 0]) < .02) & (best >= .35); but[axe] = D[axe] * np.array([0, 1, 1.0]); c = but - D; ecart.append(np.linalg.norm(c, axis=1).max())
        for r in range(min(dedans.shape[1], 9)):
            w = math.exp(-(r * pas / 4.5) ** 2); q = dedans[:, r]; C[k][0][q] += c * w * w; C[k][1][q] += w
    print("   bords recousus, plus grand ecart ferme %.2f mm" % max(ecart)); return [D + c / np.maximum(w, 1e-9)[:, None] * (w > 0)[:, None] for (_, D, _, _), (c, w) in zip(L, C)]


def tout():
    O, A, t0 = EX.noeuds(), {}, time.time(); tot = 0
    for nom, n in O.items():
        V, F, k, L, X = [], [], 0, [], []
        for p in n.pan:
            if hasattr(p, "surface"):                       # bout d'epaule : la surface ronde elle-meme
                a, b = np.meshgrid(np.linspace(0, 1, 40), np.linspace(-1, 1, 221), indexing="ij"); D = p.surface(a.ravel(), b.ravel()); g_ = np.arange(a.size).reshape(a.shape); q_ = np.stack([g_[:-1, :-1], g_[1:, :-1], g_[1:, 1:], g_[:-1, 1:]], -1).reshape(-1, 4); n_ = np.cross(D[q_[:, 1]] - D[q_[:, 0]], D[q_[:, 3]] - D[q_[:, 0]]).sum(0); V.append(EX.dans_S(nom, D)); F.append((q_ if n_[2] < 0 else q_[:, ::-1]) + k); k += len(D); continue
            if p.F is None or p.genre == "cache": continue
            P, N, h, f, nt, nq = nappe(p, 1.6 if p.genre == "sangle" else 2.0); n0 = np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 3]] - P[f[:, 0]]); f = f if ((n0 * N[f[:, 0]]).sum(1) > 0).mean() > .5 else f[:, ::-1]; L.append((P, P + N * h[:, None], nt, nq)); X.append((p, f))
        for (p, f), D in zip(X, coud(L)):
            for c in ((1, -1) if p.miroir else (1,)): m = np.array([c, 1, 1.0]); V.append(EX.dans_S(nom, D * m)); F.append((f if c > 0 else f[:, ::-1]) + k); k += len(D)
        V, F = np.vstack(V), np.vstack(F); A[nom + "|v"] = V.astype(np.float32); A[nom + "|f"] = F.astype(np.int32); tot += len(F); print("%-9s %7d sommets %7d quadrangles  %.0f s" % (nom, len(V), len(F), time.time() - t0), flush=True)
    np.savez(T + "haut.npz", **A); print("total", tot, "quadrangles")


if __name__ == "__main__": tout()
