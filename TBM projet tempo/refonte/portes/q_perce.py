# -*- coding: utf-8 -*-
"""Faces sombres qui passent par-dessus le joint ou la levre claire des portes (rayon de 8 mm depuis chaque face claire)."""
from rendu import *
from points import grappes
S = charge(["FUSELAGE"], {})
def analyse(noeud):
    V, C = [], []
    for s in S:
        if s["noeud"] != noeud or s["mat"] != "TBM960_OUVRANTS": continue
        V.append(s["V"]); al = tex(s["albd"], s["livree"]); C.append(lis(al, s["UV"].mean(1))[:, :3] * 255)
    V, C = np.concatenate(V).astype(float), np.concatenate(C); n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); ar = np.linalg.norm(n, axis=1) / 2; n /= 2 * ar[:, None] + 1e-20; c = V.mean(1)
    clair = (C.min(1) > 150) & (C.max(1) < 195) & (C.max(1) - C.min(1) < 9); noir = C.max(1) < 60; print(noeud, "faces claires %d (%.0f cm2), sombres %d" % (clair.sum(), ar[clair].sum() * 1e4, noir.sum()))
    # subdivise les grandes faces claires : 6 points par face
    B = np.array([(1/3, 1/3, 1/3), (.8, .1, .1), (.1, .8, .1), (.1, .1, .8), (.45, .45, .1), (.1, .45, .45)]); ic = np.flatnonzero(clair); P = np.einsum("kb,nbc->nkc", B, V[ic]).reshape(-1, 3); N = np.repeat(n[ic], len(B), 0); A = np.repeat(ar[ic] / len(B), len(B)); idn = np.flatnonzero(noir); T0, T1, T2 = V[idn, 0], V[idn, 1], V[idn, 2]; e1, e2 = T1 - T0, T2 - T0; couvert = np.zeros(len(P), bool); qui = np.full(len(P), -1)
    lo, hi = V[idn].min(1) - .009, V[idn].max(1) + .009
    for k in range(len(P)):
        m = np.flatnonzero(((P[k] > lo) & (P[k] < hi)).all(1))
        if not len(m): continue
        h = np.cross(N[k], e2[m]); a = (e1[m] * h).sum(1); ok = np.abs(a) > 1e-12; f = np.where(ok, 1 / np.where(ok, a, 1), 0); s_ = P[k] - T0[m]; u = f * (s_ * h).sum(1); q = np.cross(s_, e1[m]); v = f * (q @ N[k]); t = f * (e2[m] * q).sum(1)
        g = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 2e-4) & (t < .008)
        # la face sombre doit etre tournee vers nous (sinon le jeu ne la dessine pas de ce cote)
        g &= (n[idn[m]] @ N[k]) > .05
        if g.any(): couvert[k] = True; qui[k] = idn[m[np.argmax(g)]]
    print("   points clairs couverts par du sombre : %d sur %d, %.1f cm2" % (couvert.sum(), len(P), A[couvert].sum() * 1e4)); X, AA = P[couvert], A[couvert]; reste = np.ones(len(X), bool); L = []
    while reste.any():
        i = np.flatnonzero(reste)[0]; g = np.zeros(len(X), bool); g[i] = True
        while True:
            d = np.array([np.linalg.norm(X[g] - x, axis=1).min() < .012 for x in X]) & reste
            if (d == g).all(): break
            g = d
        reste &= ~g; L.append((AA[g].sum() * 1e4, X[g].mean(0), X[g].max(0) - X[g].min(0), int(g.sum())))
    for a, c_, t_, k_ in sorted(L, key=lambda l: -l[0])[:16]: print("   %6.2f cm2  centre ferme %s  etendue mm %s  (%d points)" % (a, c_.round(3), (t_ * 1000).round(0), k_))
for q in ("PORTE_PILOTE_MESH", "PORTE_CABINE_MESH"): analyse(q)
