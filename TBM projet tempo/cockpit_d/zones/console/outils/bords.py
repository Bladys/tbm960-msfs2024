# -*- coding: utf-8 -*-
"""bords.py [niveau] [noeud...] : aretes libres et aretes a plus de deux faces de chaque piece, apres soudure a 0,002 mm."""
import sys, json, collections, numpy as np
N = sys.argv[1] if len(sys.argv) > 1 else "0"; A = np.load("../brouillon/pieces_%s.npz" % N)
for k, par, fins in json.loads(bytes(A["__j"]).decode()):
    if sys.argv[2:] and k not in sys.argv[2:]: continue
    v = A[k + "|v"]; n = A[k + "|n"]; f = A[k + "|f"]; inv = np.arange(len(v))
    for dec in (0., .5): _, inv2 = np.unique(np.floor(v / 2e-3 + dec).astype(np.int64), axis=0, return_inverse=True); inv = inv2.ravel() if dec == 0. else np.array([min(z) for z in [()]] or [0]) if False else inv; break
    o = np.r_[0, np.cumsum(n)]; C = collections.Counter(); S = collections.Counter()
    for i in range(len(n)):
        q = inv[f[o[i]:o[i + 1]]]; q = [a for a, b in zip(q, np.roll(q, 1)) if a != b]
        for a, b in zip(q, q[1:] + q[:1]): C[(min(a, b), max(a, b))] += 1; S[(a, b)] += 1
    l = [e for e, c in C.items() if c == 1]; m = sum(c > 2 for c in C.values()); d = sum(c > 1 for c in S.values()); w = v[np.unique(inv, return_index=True)[1]]
    print("%-16s aretes libres %4d (%.0f mm), a plus de deux faces %d, meme sens %d" % (k, len(l), sum(np.linalg.norm(w[a] - w[b]) for a, b in l), m, d))
