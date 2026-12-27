# -*- coding: utf-8 -*-
"""coupe_coin.py : coupes verticales de ma structure et de la casquette de coque, pres du coin haut des ecrans (lecture seule chez coque)."""
import sys, json, numpy as np
sys.argv = ["x"]; sys.path[:0] = ["H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/src"]
import essai as ES, construit as CN, repere as R
z = np.load("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail/nappes.npz"); I = json.loads(z["info"].tobytes().decode()); K = [k for k, n in enumerate(I) if n["noeud"] == "COQ_CASQUETTE" and "%d_b_v" % k in z.files]
def tr(V, F): return np.array([(V[g[0]], V[g[k]], V[g[k + 1]]) for g in F for k in range(1, len(g) - 1)], float)
CN.HAUTES = False; CN.construit(); L = {o.name: o for o in ES.OBJ if o.ou == "BAS"}
def tri(o): V = o.piece.v @ o.M[:3, :3].T + o.M[:3, 3]; return tr(V, o.piece.f)
T = {n: tri(L[n]) for n in ("PLANCHE_STRUCTURE", "PLANCHE_STRUCTURE_JOINTS")}
for k in K: T["casq:" + I[k]["ile"]] = tr(z["%d_b_v" % k], [tuple(int(i) for i in (q if len(set(q.tolist())) == 4 else dict.fromkeys(q.tolist()))) for q in z["%d_b_q" % k]])
def coupe(T, x0):
    S = []
    for t in T:
        d = t[:, 0] - x0
        if d.min() > 0 or d.max() < 0: continue
        p = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            if d[a] * d[b] < 0: w = d[a] / (d[a] - d[b]); p.append(t[a] + w * (t[b] - t[a]))
        if len(p) == 2: S.append(np.array(p)[:, 1:])
    return S
for x0 in (17.0, 17.6, 17.9, 18.1, 18.3, 18.36, 18.42, 18.5, 18.7, 18.9, 19.1, 19.25, -18.4):
    print("--- coupe x =", x0)
    for n, t in T.items():
        S = [s for s in coupe(t, x0) if 18.0 < s[:, 0].max() and s[:, 0].min() < 19.6 and s[:, 1].max() > -113.35]
        if S: S = sorted(S, key=lambda s: s[:, 0].mean()); print("  ", n, "; ".join("(%.3f %.3f)-(%.3f %.3f)" % (*s[0], *s[1]) for s in S[:16]))
