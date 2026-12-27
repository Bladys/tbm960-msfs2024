# -*- coding: utf-8 -*-
"""Quelles faces claires du carenage fixe se voient, porte cabine ouverte, depuis des places plausibles d'une personne ou d'une camera."""
from teintes import *
from rendu import _couche
S = charge(["FUSELAGE", "AILE_GAUCHE"]); op = [k for k, s in enumerate(S) if not (s["dec"] or s["verre"])]; C_ = {}
v = np.array([.66, -.50, -5.10]); tot = {}
for nom, o in (("debout derriere, a 1,6 m", (1.7, .55, -6.2)), ("debout de cote", (2.4, .55, -5.2)), ("accroupi derriere", (1.6, -.55, -6.0)), ("accroupi de cote", (2.0, -.75, -5.3)), ("au ras du sol dessous", (1.3, -1.15, -5.7)), ("sur la marche", (.95, .75, -5.35)), ("depuis la cabine", (.35, .55, -5.6)), ("devant, sous l'aile", (1.6, -.9, -4.4))):
    K = vers(o, v, champ=.30); tri, pc, ou, X, ok, T0 = _couche([S[k] for k in op], K, 700, 520, "z"); vu = np.unique(T0); r = []
    for k in np.unique(pc[vu]):
        s = S[op[k]]
        if s["noeud"] not in ("FUSELAGE_MESH", "PORTE_CABINE_MESH") or not s["mat"].endswith("FUSELAGE_AR"): continue
        q = ou[vu[pc[vu] == k]]; ce = s["V"][q].mean(1); g = (np.abs(ce - v) < (.45, .40, .40)).all(1); q = q[g]
        if not len(q): continue
        t = dict(s); t["UV"] = s["UV"][q]; c = teinte_faces(t, LIVREE); m = c.mean(1) > 60; m &= ~((c.max(1) - c.min(1)) > 60)
        for f, cc in zip(q[m], c[m]): n = int(((T0 == vu[pc[vu] == k][0]) * 0).sum()); r.append((s["noeud"], int(f), cc.round().astype(int).tolist(), s["V"][f].mean(0).round(3).tolist()))
    px = np.zeros(len(tri), int); np.add.at(px, T0, 1); print("%-28s faces claires vues : %d" % (nom, len(r)))
    for n_, f, cc, ce in r[:14]:
        k = [i for i in range(len(op)) if S[op[i]]["noeud"] == n_ and S[op[i]]["mat"].endswith("FUSELAGE_AR")][0]; w = np.nonzero((pc == k) & (ou == f))[0]; print("      %-18s %s  teinte %s  %d pixels" % (n_, ce, cc, px[w].sum()))
