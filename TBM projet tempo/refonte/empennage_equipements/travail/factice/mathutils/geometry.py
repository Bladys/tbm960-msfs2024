# -*- coding: utf-8 -*-
"""triangulation de Delaunay contrainte (points de scipy, aretes imposees par retournement), meme appel que mathutils.geometry.delaunay_2d_cdt."""
import numpy as np
from scipy.spatial import Delaunay


def cdt(P, E, dedans):
    P = np.asarray(P, float); n = len(P); c0 = P.mean(0); Q = P - c0; e_ = max(np.ptp(Q, axis=0)) or 1.0; X = Q / e_; pt = [(float(a), float(b)) for a, b in X]
    def ori(a, b, c): (ax, ay), (bx, by), (cx, cy) = pt[a], pt[b], pt[c]; return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    M = {}
    def met(a, b, c): M[(a, b)] = c; M[(b, c)] = a; M[(c, a)] = b
    def ote(a, b, c): del M[(a, b)], M[(b, c)], M[(c, a)]
    for a, b, c in Delaunay(X, qhull_options="Qbb Qc Qz Q12").simplices.tolist():
        s = ori(a, b, c)
        if abs(s) < 1e-15: continue
        met(a, b, c) if s > 0 else met(a, c, b)
    vois = {}
    def autour(a):                                                              # sommets relies a a
        return [(u, v) for (x, u), v in M.items() if x == a]
    fixe = set(); pile = [tuple(e) for e in E]; par = {}
    while pile:
        a, b = pile.pop()
        if a == b: continue
        if (a, b) in M or (b, a) in M: fixe.add((min(a, b), max(a, b))); continue
        ax, ay = pt[a]; bx, by = pt[b]; lg = ((bx - ax) ** 2 + (by - ay) ** 2) ** .5; d = None; coupe = None
        for u, v in autour(a):
            ou, ov = ori(a, b, u) / lg, ori(a, b, v) / lg
            for w, o in ((u, ou), (v, ov)):
                if abs(o) < 1e-12 and 0 < (pt[w][0] - ax) * (bx - ax) + (pt[w][1] - ay) * (by - ay) < lg * lg: coupe = w
            if ou < 0 < ov and ((pt[u][0] - ax) * (bx - ax) + (pt[u][1] - ay) * (by - ay) > 0 or (pt[v][0] - ax) * (bx - ax) + (pt[v][1] - ay) * (by - ay) > 0) and ori(u, v, a) * ori(u, v, b) < 0: d = (u, v)
        if coupe is not None: pile += [(a, coupe), (coupe, b)]; continue
        if d is None: raise RuntimeError("arete %d-%d introuvable, %s %s" % (a, b, P[a], P[b]))
        file, (u, v) = [], d
        while True:                                                             # aretes traversees, de a vers b
            file.append((u, v)); w = M.get((v, u))
            if w is None: raise RuntimeError("arete %d-%d sort du domaine, %s %s" % (a, b, P[a], P[b]))
            if w == b: break
            o = ori(a, b, w) / lg
            if abs(o) < 1e-12: coupe = w; break
            u, v = (w, v) if o < 0 else (u, w)
        if coupe is not None: pile += [(a, coupe), (coupe, b)]; continue
        tours = 0
        while file:
            u, v = file.pop(0); tours += 1
            if tours > 20000: raise RuntimeError("retournements sans fin")
            if (min(u, v), max(u, v)) in fixe: raise RuntimeError("bords croises : %s-%s et %s-%s" % (P[a], P[b], P[u], P[v]))
            c, w = M[(u, v)], M[(v, u)]
            if ori(c, w, v) > 1e-16 and ori(w, c, u) > 1e-16:                    # quadrilatere convexe : on retourne
                ote(u, v, c); ote(v, u, w); met(c, w, v); met(w, c, u); o1, o2 = ori(a, b, c), ori(a, b, w)
                if {c, w} != {a, b} and c not in (a, b) and w not in (a, b) and o1 * o2 < 0: file.append((c, w) if o1 < 0 else (w, c))
            else: file.append((u, v))
        fixe.add((min(a, b), max(a, b)))
    pile = [e for e in M if e[0] < e[1]]; tours = 0
    while pile and tours < 200000:                                              # retablit Delaunay hors des aretes imposees
        u, v = pile.pop(); tours += 1
        if (min(u, v), max(u, v)) in fixe or (u, v) not in M or (v, u) not in M: continue
        c, w = M[(u, v)], M[(v, u)]; A = [pt[i] for i in (u, v, c)]; dx, dy = pt[w]; m = [(x - dx, y - dy) for x, y in A]; q = [x * x + y * y for x, y in m]
        det = q[0] * (m[1][0] * m[2][1] - m[2][0] * m[1][1]) - q[1] * (m[0][0] * m[2][1] - m[2][0] * m[0][1]) + q[2] * (m[0][0] * m[1][1] - m[1][0] * m[0][1])
        if det > 1e-14 and ori(c, w, v) > 1e-16 and ori(w, c, u) > 1e-16: ote(u, v, c); ote(v, u, w); met(c, w, v); met(w, c, u); pile += [(u, w), (w, v), (v, c), (c, u)]
    T = []; vus = set()
    for (a, b), c in M.items():
        k = tuple(sorted((a, b, c)))
        if k not in vus: vus.add(k); i = (a, b, c).index(min(a, b, c)); T.append(((a, b, c) * 2)[i:i + 3])
    if dedans:                                                                  # retire ce qu'on atteint du dehors sans franchir une arete imposee
        dehors = set(); pile = [(a, b) for (a, b) in M if (b, a) not in M and (min(a, b), max(a, b)) not in fixe]
        while pile:
            a, b = pile.pop(); c = M.get((a, b))
            if c is None: continue
            k = tuple(sorted((a, b, c)))
            if k in dehors: continue
            dehors.add(k); pile += [(y, x) for x, y in ((a, b), (b, c), (c, a)) if (min(x, y), max(x, y)) not in fixe]
        T = [t for t in T if tuple(sorted(t)) not in dehors]
    return T


def delaunay_2d_cdt(V, E, F, sortie, eps, ids=True):
    P = np.array([(float(v[0]), float(v[1])) for v in V]); d = {}; ou = []                 # points confondus reunis, comme Blender
    for i, p in enumerate(P):
        k = tuple(np.round(p / max(eps, 1e-9)).astype(int)); ou.append(d.setdefault(k, len(d)))
    G = np.zeros((len(d), 2)); ori = [[] for _ in d]
    for i, j in enumerate(ou): G[j] = P[i]; ori[j].append(i)
    T = cdt(G, [(ou[a], ou[b]) for a, b in E], sortie in (1,)); return [tuple(g) for g in G], [], [tuple(t) for t in T], ori, [], []


def tessellate_polygon(B):
    P = [(float(v[0]), float(v[1])) for b in B for v in b]; E, o = [], 0
    for b in B: E += [(o + i, o + (i + 1) % len(b)) for i in range(len(b))]; o += len(b)
    try: T = cdt(np.array(P), E, True)
    except RuntimeError as e: print('contour croise, eventail :', str(e)[:150]); return [(0, i, i + 1) for i in range(1, len(P) - 1)]
    R = []; X = np.array(P)
    for t in T:                                                                 # regle pair ou impair pour les trous
        x, y = X[list(t)].mean(0); k = 0
        for a, b in E:
            (x0, y0), (x1, y1) = P[a], P[b]
            if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0): k += 1
        if k % 2: R.append(t)
    return R
