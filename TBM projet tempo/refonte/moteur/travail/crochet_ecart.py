# -*- coding: utf-8 -*-
"""Barre rangee, porte fermee : de combien faut-il l'ecarter de la porte pour que le crochet propose (rayon .14) ne la traverse plus, selon l'angle dont on la tourne sur elle-meme ?"""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
src = open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/crochet_range.py", encoding="utf-8").read().split("dehors = T_(")[0]; exec(src)
P0 = T_(Z); porte = np.array(["PORTE" in q for q in Q]); KP = cKDTree(X[porte]); KA = cKDTree(X[~porte]) if (~porte).any() else None
a_, b_ = T_(base_[None])[0], T_((base_ + ax * 6)[None])[0]; dir_ = (b_ - a_) / np.linalg.norm(b_ - a_); e, i = KP.query(a_[None]); ce = np.array([0, 4.0, a_[2]]); n = ce - a_; n -= (n @ dir_) * dir_; n /= np.linalg.norm(n); print("normale", n.round(2), "axe range", dir_.round(3))
for ang in range(0, 360, 15):
    P = T_(tourne(Z, base_, ang)); E = T_(tourne(G, base_, ang)); r = []
    for h in np.arange(0, 1.01, .05):
        d1 = KP.query(P + n * h)[0].min(); d2 = KP.query(E + n * h)[0].min(); d3 = KA.query(P + n * h)[0].min() if KA else 9
        r.append((h, d1, d2, d3))
    ok = [x for x in r if x[1] >= .17 and x[2] >= .06]; print("angle %3d : ecart 0 -> crochet %.2f, epingle %.2f ; premier ecart libre %s" % (ang, r[0][1], r[0][2], "%.2f in (crochet %.2f, epingle %.2f, autres pieces %.2f)" % ok[0] if ok else "aucun sous 1 in"), flush=True)
A1 = T_(ACT)
for h in np.arange(0, .51, .05): print("crochet actuel, ecart %.2f : %.2f in" % (h, KP.query(A1 + n * h)[0].min()))
