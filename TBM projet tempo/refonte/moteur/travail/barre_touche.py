# -*- coding: utf-8 -*-
"""Barre rangee sur la porte : ou touche-t-elle la porte (distance de son axe aux faces, station par station) ? Rayon .1925 (tube bas) ou .1775 (tube haut)."""
src = open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/crochet_ecart2.py", encoding="utf-8").read().split("Z = ligne(")[0]; exec(src)
import pickle
g = pickle.load(open(TR + "sources.pkl", "rb"))
for nom, T in (("aujourd'hui", P._tirant(1)), ("pied corrige", P._tirant2(1))):
    q, d0, r = T["q"], T["d0"], T["range_"]; f = r(np.array([T["F"], T["F"]]))[0]; Lf = float((f - q) @ d0); print(nom, "longueur rangee %.2f, pied (%.2f, %.2f, s %.2f)" % (Lf, f[0], f[1], -3.85 - f[2]), "bout du tube a", round(Lf - .78, 2))
    A = np.array([q + d0 * k for k in np.arange(.6, Lf - .78 + .01, .1)]); TT, W = [], []
    for s_ in S:
        if not s_["noeud"].startswith("PORTE_G"): continue
        p = s_["V"] / IN; m = ((p.max(1) > A.min(0) - 1) & (p.min(1) < A.max(0) + 1)).all(1); TT.append(p[m]); W += [s_["mat"][7:]] * int(m.sum())
    TT = np.concatenate(TT); X, id_ = [], []
    for i, t in enumerate(TT): x = pts(t[None], .06); X.append(x); id_.append(np.full(len(x), i))
    X, id_ = np.concatenate(X), np.concatenate(id_); K = cKDTree(X); d, j = K.query(A); src_ = {}
    for n in ("FERRURE_TIRANT_G",): src_[n] = cKDTree(np.asarray(g[n]["tri"], float).mean(1))
    for a, e, h in zip(A, d, j):
        if e < .1925 and int(round(float((a - q) @ d0) * 10)) % 3 == 0:
            c = TT[id_[h]].mean(0); fr = src_["FERRURE_TIRANT_G"].query(c)[0] < .02; no = np.cross(TT[id_[h]][1] - TT[id_[h]][0], TT[id_[h]][2] - TT[id_[h]][0]); no /= np.linalg.norm(no) + 1e-12; print("   a %4.1f in du pivot (s %.1f, y %.1f) : %.2f in de %s%s, normale (%.2f, %.2f, %.2f)" % ((a - q) @ d0, -3.85 - a[2], a[1], e, W[id_[h]], " (ferrure)" if fr else "", *no))
