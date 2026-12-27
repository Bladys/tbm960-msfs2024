# -*- coding: utf-8 -*-
"""vus.py : pour chaque nappe basse, part vue et distance la plus courte depuis les yeux du pilote, de la place droite et de la cabine ; en tire la densite de texture (densite.json)."""
from jours import *
import noyau
def images_(K, tri, L=420, H=300): X = image(tri, K, L, H, "vus"); return X
def tout():
    with np.load("nappes.npz") as z: d = {k: z[k] for k in z.files}
    I = json.loads(bytes(d["info"]).decode()); P, T, S = [], [], []
    for k, n in enumerate(I):
        if "%d_b_v" % k not in d or n["noeud"] == "COQ_ARRIERE_PROVISOIRE": continue
        v, q = d["%d_b_v" % k], d["%d_b_q" % k]; t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); P.append(v[t]); T += [k] * len(t)
    nc = len(T); T = np.array(T); A = np.concatenate(P); aire = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1) / 2 * 25.4 ** 2; Q = [m[0][m[1] if m[1].shape[1] == 3 else np.concatenate([m[1][:, [0, 1, 2]], m[1][:, [0, 2, 3]]])] for m in voisins()] + [e[0][e[1]] for e in exterieur()]
    tri = np.concatenate([A] + Q); yeux = [(11.4, 25.2, -135.0), (12.6, 22.3, -142.5), (6, 24, -132), (-11.4, 25.2, -135.0), (-6, 24, -132), (0, 22, -150), (14, 16, -138), (-14, 16, -138)]; px = np.zeros(nc); dm = np.full(nc, 1e9); g = .95; L, H = 420, 300; cote = 2 * g / H
    for o in yeux:
        for lac in range(-150, 181, 45):
            for ta in (-55, -15, 25):
                a, b = np.radians(lac), np.radians(ta); v = np.array([np.sin(a) * np.cos(b), np.sin(b), np.cos(a) * np.cos(b)]); o_ = np.array(o, float); X = image(tri, camera(o_, o_ + v * 20, g), L, H, "vus"); t = X[..., 0].astype(int); ok = (t >= 0) & (t < nc); c = t[ok]
                if not len(c): continue
                C = A[c].mean(1); r = np.linalg.norm(C - o_, axis=1) * 25.4; gn = np.cross(A[c, 1] - A[c, 0], A[c, 2] - A[c, 0]); gn /= np.linalg.norm(gn, axis=1)[:, None] + 1e-12; w = np.abs((gn * (C - o_)).sum(1)) / (r / 25.4); np.maximum.at(px, c, 0); s = (r * cote) ** 2 / np.maximum(w, .1); vu = np.bincount(c, s, nc); px[:] = np.maximum(px, np.minimum(vu, aire[:nc])); np.minimum.at(dm, c, r / np.maximum(w, .35))
    o = {}
    for k in sorted(set(T.tolist())):
        g_ = T == k; ar = aire[g_].sum(); f = px[g_].sum() / ar; q = dm[g_]; w = q < 1e8; di = float(np.quantile(q[w], .10)) if w.any() else 9999; e = float(np.clip(430 / di, .42, 1.1)) if f > .015 else .28; o["%s|%s" % (I[k]["noeud"], I[k]["ile"])] = dict(aire=round(float(ar) / 100, 1), vu=round(float(f), 3), dist=round(di), ech=round(e, 2))
    json.dump(o, open("densite.json", "w"), indent=0); A_ = sum(v["aire"] for v in o.values()); B_ = sum(v["aire"] * v["ech"] ** 2 for v in o.values()); print("aire %.0f cm2 ; aire ponderee %.0f cm2 ; densite pour 65 %% de remplissage : %.2f px/mm a ech 1" % (A_, B_, (.65 * 4096 ** 2 / (B_ * 100)) ** .5))
    for k, v in sorted(o.items(), key=lambda x: -x[1]["aire"] * x[1]["ech"] ** 2)[:46]: print("%-46s %s" % (k, v))
if __name__ == "__main__": tout()
