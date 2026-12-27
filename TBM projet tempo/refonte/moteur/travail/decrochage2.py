# -*- coding: utf-8 -*-
"""Decrochage du crochet en Z, version legere (positions relevees dans pied_barre_calc.py et crochet_course.py). d : degres depuis la position accrochee ; e : retrait de la tige, pouces."""
import numpy as np
V = lambda x, y, s: np.array([x, y, -3.85 - s]); n_ = lambda v: v / np.linalg.norm(v)
o, F = V(22.15, 35.26, 61.71), V(20.55, 10.16, 65.22); u = n_(F - o); rang = n_(V(22.79, 31.04, 40.27) - o); wax = n_(np.cross(u, rang)); tot = np.degrees(np.arccos(u @ rang)); COURSE = 4.60
A, B = V(20.65, 10.60, 65.6), V(21.15, 10.45, 70.9); t = n_(B - A); up = np.array([0, 1., 0]); up = n_(up - (up @ t) * t); Lo = lambda a, b: A + a * t + b * up; RI, RO, RC, RT = .50, .60, .14, .16
def arrondi(P, r, n=7):
    R = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]; p, q = b + n_(a - b) * r, b + n_(c - b) * r; R += [(1 - s) ** 2 * p + 2 * s * (1 - s) * b + s * s * q for s in np.linspace(0, 1, n)]
    return np.array(R + [P[-1]])
def fin(P, n=4): return np.concatenate([a + (b - a) * np.linspace(0, 1, n, endpoint=False)[:, None] for a, b in zip(P[:-1], P[1:])] + [P[-1:]])
def etude(bout):
    # le bout est coupe net : le dernier point de l'axe est a RC du bas pour que sa bille finisse au bout
    C = [Lo(-.50, .32), Lo(-.50, -.36), Lo(.74, -.36), Lo(.74, -(bout - RC))]; Z = fin(arrondi(np.array(C), .30)); hd = n_(C[3] - C[2]); h0 = C[2]
    D, E = np.arange(0, 5.01, .1), np.arange(0, 1.601, .02); dd, ee = np.meshgrid(D, E, indexing="ij"); r = np.radians(dd)[..., None, None]; X = Z[None, None] - (u * ee[..., None])[:, :, None] - o; X = o + X * np.cos(r) + np.cross(wax, X) * np.sin(r) + (X @ wax)[..., None] * wax * (1 - np.cos(r))
    a = (X - A) @ t; y = X - A - a[..., None] * t; rho = np.linalg.norm(y, axis=-1); dr = np.maximum(np.maximum(RI - rho, rho - RO), 0); da = np.maximum(-a, 0); dist = np.hypot(dr, da); ins = (dr == 0) & (da == 0); p = np.where(ins, RC + np.minimum(np.minimum(rho - RI, RO - rho), a), RC - dist)
    k = X - h0; g = np.linalg.norm(k - (k @ hd)[..., None] * hd, axis=-1); near = (np.abs(rho - .55) < .22) & ((y @ up) < 0) & (g < .4); pt = np.where(near, np.minimum(p, g + RC - RT), p); P = np.maximum(pt, 0).max(-1); libre = a.max(-1) < -.16
    # ce qui se voit : hors du tube (au-dessus de la paroi exterieure ou au bord de la bouche)
    haut = ((rho + RC) * ((y @ up) > 0) * (a > 0)).max(-1)
    best = np.full(P.shape, 9.0); best[0, 0] = P[0, 0]; prev = {}; todo = [(0, 0)]
    for _ in range(400):
        nb = best.copy()
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                s = np.full(P.shape, 9.0); s[max(di, 0):P.shape[0] + min(di, 0), max(dj, 0):P.shape[1] + min(dj, 0)] = best[max(-di, 0):P.shape[0] - max(di, 0), max(-dj, 0):P.shape[1] - max(dj, 0)]; nb = np.minimum(nb, np.maximum(s, P))
        if np.array_equal(nb, best): break
        best = nb
    print("bout a %.2f in sous l'axe (depasse de %.2f in sous le tube) : accroche %.3f ; meilleur chemin %.3f in ; sortie possible : %s" % (bout, bout - RO, P[0, 0], best[libre].min(), ", ".join("%.1f deg / %.2f in" % (D[i], E[j]) for i, j in np.argwhere(libre & (best < best[libre].min() + .004))[:3])))
    print("   montee seule :", " ".join("%.2f:%.2f/%.2f" % (E[j], P[0, j], haut[0, j]) for j in range(0, 60, 5)), "(retrait : traversee / haut du crochet)")
    lis = lambda x: x * x * (3 - 2 * x)
    def suit(nom, fd, fe):
        xs = np.linspace(0, 1, 600); q = [(P[min(int(round(tot * fd(x) / .1)), 50), min(int(round(COURSE * fe(x) / .02)), 80)], tot * fd(x), COURSE * fe(x)) for x in xs if tot * fd(x) < 5 and COURSE * fe(x) < 1.6]; m = max(q); print("   %-58s traverse de %.2f in au plus (a %.1f deg, %.2f in)" % (nom, *m))
    suit("aujourd'hui : pivote et coulisse ensemble", lis, lis)
    for e1 in (.70, .75, .80, .85, .90): f = e1 / COURSE; suit("remonte de %.2f in, puis pivote et rentre" % e1, lambda x: lis(np.clip((x - .25) / .75, 0, 1)), lambda x: f * lis(np.clip(x / .25, 0, 1)) + (1 - f) * lis(np.clip((x - .25) / .75, 0, 1)))
print("axe du pivot", wax.round(3), "angle total %.1f" % tot); print("crochet corrige :", [tuple(np.round([p[0], p[1], -3.85 - p[2]], 2)) for p in (Lo(-.50, .32), Lo(-.50, -.36), Lo(.74, -.36), Lo(.74, -1.30))])
for b in (1.30, 1.27, 1.20): etude(b)
