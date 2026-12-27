# -*- coding: utf-8 -*-
"""gros_plan(S, p, dist, champ, nom) : cherche, parmi 60 directions, celle d'ou le point p est le mieux vu, puis rend l'image. rayon = ne garde que les pieces a moins de rayon du point (vue ecorchee) ; None = tout (ce que le joueur voit)."""
from outils_rendu import *
def coupe(S, p, r):
    R = []
    for s in S:
        d = np.linalg.norm(s["V"].mean(1) - p, axis=1); g = d < r
        if g.any(): q = dict(s); q["V"] = s["V"][g]; q["UV"] = s["UV"][g]; R.append(q)
    return R
def directions(n=60):
    i = np.arange(n) + .5; f = np.arccos(1 - 2 * i / n); t = np.pi * (1 + 5 ** .5) * i; return np.stack([np.cos(t) * np.sin(f), np.cos(f), np.sin(t) * np.sin(f)], 1)
def cherche(S, p, dist, champ=.12, n=60, tol=.012, haut=None):
    p = np.array(p, float); L = []
    for u in directions(n):
        if haut is not None and u[1] > haut: continue
        if abs(u[1]) > .97: continue
        o = p + u * dist; tri = np.concatenate([s["V"] for s in S]); X = lance(tri, regarde(o, p, champ), 96, 72, "g"); t = X[..., 0].astype(int); ok = t >= 0
        if not ok.any(): L.append((0, u)); continue
        w = np.stack([1 - X[..., 1] - X[..., 2], X[..., 1], X[..., 2]], -1)[ok]; pt = np.einsum("pk,pkc->pc", w, tri[t[ok]]); L.append((int((np.linalg.norm(pt - p, axis=1) < tol).sum()), u))
    L.sort(key=lambda e: -e[0]); return L
def gros_plan(S, p, dist, champ, nom, rayon=None, n=60, L=1200, H=900, tol=.012, haut=None, u=None, soleil=None):
    p = np.array(p, float); C = coupe(S, p, rayon) if rayon else S
    if u is None: R = cherche(C, p, dist, n=n, tol=tol, haut=haut); print(nom, "meilleures vues", [(a, tuple(np.round(b, 2))) for a, b in R[:4]]); u = R[0][1]
    o = p + np.array(u) * dist; s = soleil or tuple(np.array(u) + (.3, .5, .2)); return rend(C, regarde(o, p, champ), L, H, MOI + nom if nom else None, soleil=s), C, u
