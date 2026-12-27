# -*- coding: utf-8 -*-
"""Reconnait la construction de chaque piece : empilement d'anneaux de N points (cylindres, boites arrondies, coques). python structure.py"""
import pickle, os, sys
from collections import Counter, defaultdict
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))


def anneaux(V, F):
    """rend une grille [K][N] d'indices si la piece est faite de K anneaux de N points entre deux faces de bout a N points ; sinon None"""
    n = Counter(len(f) for f in F); N = max(n)
    if N < 5 or len(V) % N: return None
    K = len(V) // N; bouts = [f for f in F if len(f) == N]
    if K < 2 or not bouts: return None
    vq = defaultdict(set)
    for f in F:
        if len(f) in (3, 4):
            for i in range(len(f)): a, b = f[i], f[(i + 1) % len(f)]; vq[a].add(b); vq[b].add(a)
        elif len(f) != N: return None
    g = [list(bouts[0])]; vu = set(g[0])
    for k in range(1, K):
        s = []
        for a in g[-1]:
            c = [b for b in vq[a] if b not in vu]
            if len(c) != 1:      # quadrilateres coupes en triangles : le voisin le plus proche
                if not c: return None
                c = [min(c, key=lambda b: np.linalg.norm(V[b] - V[a]))]
            s.append(c[0])
        if len(set(s)) != N: return None
        g.append(s); vu |= set(s)
    return np.array(g) if len(vu) == len(V) else None


if __name__ == "__main__":
    D = pickle.load(open(os.path.join(ICI, "..", "travail", "brut.pkl"), "rb")); non = []; ok = Counter()
    for k, o in D["objets"].items():
        V = np.array(o["normal"]["v"]); g = anneaux(V, o["normal"]["f"]); ta = (V.max(0) - V.min(0)) * 1000
        if g is None: non.append((k, len(V), sum(len(f) - 2 for f in o["normal"]["f"]), Counter(len(f) for f in o["normal"]["f"]).most_common(4), np.round(ta, 1).tolist(), len(set(o["normal"]["m"]))))
        else: ok[g.shape] += 1
    print("anneaux :", sum(ok.values()), sorted(ok.items(), key=lambda x: -x[1])); print("autres :", len(non))
    for n in non: print("  ", n)
