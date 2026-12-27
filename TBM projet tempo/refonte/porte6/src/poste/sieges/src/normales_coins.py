# -*- coding: utf-8 -*-
"""normales_coins.py : cherche les coins dont la normale d'eclairage s'ecarte trop de sa face (une face y parait noire ou retournee). Sans Blender. Cuirs (basses.npz) puis noeuds (noeuds.npz)."""
import sys, json
import numpy as np
T = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/travail/"


def triangles_coins(st, fi):
    """Normale de chaque face (par eventail, moyenne des aires) pour des faces de n cotes."""
    return st, fi


def cuirs(seuil=.30):
    d = np.load(T + "basses.npz", allow_pickle=True); J = json.load(open(T + "basses.json", encoding="utf8")); nb = 0
    for nom in J:
        v, f, n, p = (d[nom + "|" + k] for k in ("v", "f", "n", "pan")); tri = f[:, 3] < 0; g = f.copy(); g[tri, 3] = g[tri, 2]; N = np.cross(v[g[:, 2]] - v[g[:, 0]], v[g[:, 3]] - v[g[:, 1]]); N[tri] = np.cross(v[g[tri, 1]] - v[g[tri, 0]], v[g[tri, 2]] - v[g[tri, 0]])
        A = np.linalg.norm(N, axis=1) / 2; N = N / np.maximum(2 * A, 1e-9)[:, None]; c = (n * N[:, None]).sum(2); c[tri, 3] = 1; m = c.min(1); k = np.nonzero(m < seuil)[0]; nb += len(k); print("%-9s %5d faces, %3d douteuses" % (nom, len(f), len(k)))
        for i in k[np.argsort(m[k])][:10]: print("     %-22s min %.2f  aire %6.1f mm2  centre %s  N %s" % (J[nom][p[i]]["nom"], m[i], A[i], v[f[i][f[i] >= 0]].mean(0).round(1), N[i].round(2)))
    return nb


def noeuds(seuil=.30):
    A = np.load(T + "noeuds.npz"); J = json.load(open(T + "noeuds.json", encoding="utf8")); nb = 0
    for j in J:
        n = j["nom"]; v, fi, fn, no, m = (A[n + "|" + k] for k in ("v", "fi", "fn", "n", "m")); st = np.r_[0, np.cumsum(fn)]; P = v[fi]; nx = np.arange(len(fi)) + 1; nx[st[1:] - 1] = st[:-1]; o = np.repeat(np.arange(len(fn)), fn); C = np.zeros((len(fn), 3)); w = np.cross(P - P[st[:-1]][o], P[nx] - P[st[:-1]][o]); np.add.at(C, o, w); a = np.linalg.norm(C, axis=1); C = C / np.maximum(a, 1e-9)[:, None]; c = (no * C[o]).sum(1); mi = np.ones(len(fn)); np.minimum.at(mi, o, c); k = np.nonzero((mi < seuil) & (a > .02))[0]; nb += len(k)
        if len(k):
            print("%-24s %3d faces douteuses" % (n, len(k)))
            for i in k[np.argsort(mi[k])][:5]: print("     %-26s min %.2f  aire %6.1f mm2  centre %s" % (j["mats"][m[i]], mi[i], a[i] / 2, P[st[i]:st[i + 1]].mean(0).round(1)))
    return nb


if __name__ == "__main__":
    if "noeuds" in sys.argv: print("total", noeuds())
    else: print("total", cuirs())
