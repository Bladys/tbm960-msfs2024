# -*- coding: utf-8 -*-
"""Outils pour chercher la trajectoire de l'issue de secours : champ de distance aux pieces fixes (grille .25 in) et points du panneau mobile."""
import sys, os, numpy as np
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/"; sys.path.insert(0, D + "src")
import cotes_fuselage as F
from scipy.ndimage import distance_transform_edt, map_coordinates
Z = np.load(D + "cabine_geo.npz"); PAS = .25; LO = np.array([-28.0, -17.0, -245.0]); HI = np.array([24.0, 37.0, -150.0]); N = np.ceil((HI - LO) / PAS).astype(int) + 1


def seme(V, T, pas):
    """points repartis sur les triangles, au plus pas entre voisins"""
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; l = np.maximum(np.linalg.norm(b - a, axis=1), np.maximum(np.linalg.norm(c - a, axis=1), np.linalg.norm(c - b, axis=1))); n = np.minimum(np.ceil(l / pas).astype(int), 400); Q = [V]
    for k in np.unique(n):
        g = n == k; i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1), indexing="ij"); m = i + j <= k; i, j = i[m] / k, j[m] / k; Q.append((a[g][:, None] * (1 - i - j)[None, :, None] + b[g][:, None] * i[None, :, None] + c[g][:, None] * j[None, :, None]).reshape(-1, 3))
    return np.concatenate(Q)


NOMS = sorted({k[:-2] for k in Z.files}); FIXES = [n for n in NOMS if n.startswith("FUSELAGE|")]; MOB = [n for n in NOMS if n.startswith("ISSUE")]


def champ(noms, f):
    """distance (in) de chaque noeud de la grille a la surface la plus proche"""
    g = D + f
    if os.path.exists(g): return np.load(g)
    O = np.ones(N, bool)
    for n in noms:
        P = seme(Z[n + "|V"], Z[n + "|T"], .2); i = np.round((P - LO) / PAS).astype(int); m = np.all((i >= 0) & (i < N), 1); i = i[m]; O[i[:, 0], i[:, 1], i[:, 2]] = False
    E = (distance_transform_edt(O) * PAS).astype(np.float32); np.save(g, E); return E


def dist(E, P): return map_coordinates(E, ((P - LO) / PAS).T, order=1, mode="nearest")


def mobiles(pas=.8):
    """points du panneau (repere ferme), par groupe"""
    R = {}
    for n in MOB: g = n.split("|")[0]; R.setdefault(g, []).append(seme(Z[n + "|V"], Z[n + "|T"], pas))
    return {g: np.unique(np.round(np.concatenate(v), 2), axis=0) for g, v in R.items()}


def seme_boite(V, T, lo, hi, pas):
    """points sur les triangles, au pas voulu, seulement dans la boite : les triangles sont coupes en quatre jusqu'a la taille du pas"""
    P = V[T]; R = []
    while len(P):
        P = P[np.all((P.max(1) >= lo) & (P.min(1) <= hi), 1)]; l = np.max(np.linalg.norm(P - np.roll(P, 1, 1), axis=2), 1); k = l <= pas; R.append(P[k].mean(1)); P = P[~k]
        if len(P): a, b, c = P[:, 0], P[:, 1], P[:, 2]; ab, bc, ca = (a + b) / 2, (b + c) / 2, (c + a) / 2; P = np.concatenate([np.stack(t, 1) for t in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca))])
    return np.concatenate(R) if R else np.zeros((0, 3))


class Fin:
    """champ de distance fin dans des boites, grossier ailleurs"""
    def __init__(s, E, noms, boites, pas=.08, f=None):
        s.E, s.pas, s.B = E, pas, []
        for q, (lo, hi) in enumerate(boites):
            lo, hi = np.array(lo, float), np.array(hi, float); g = D + "%s_%d.npy" % (f, q)
            if f and os.path.exists(g): e = np.load(g)
            else:
                n = np.ceil((hi - lo) / pas).astype(int) + 1; o = np.ones(n, bool)
                for m in noms:
                    p = seme_boite(Z[m + "|V"], Z[m + "|T"], lo - .3, hi + .3, pas * 1.1); i = np.round((p - lo) / pas).astype(int); i = i[np.all((i >= 0) & (i < n), 1)]; o[i[:, 0], i[:, 1], i[:, 2]] = False
                e = (distance_transform_edt(o) * pas).astype(np.float32); np.save(g, e) if f else None
            s.B.append((lo, hi, e))

    def __call__(s, P):
        d = dist(s.E, P)
        for lo, hi, e in s.B:
            m = np.all((P > lo + .4) & (P < hi - .4), 1)
            if m.any(): d[m] = map_coordinates(e, ((P[m] - lo) / s.pas).T, order=1, mode="nearest")
        return d
