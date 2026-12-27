# -*- coding: utf-8 -*-
"""Teinte des faces a repeindre dans la base et dans chaque livree ; et module POSTE : a-t-il des pieces pres du cadre pilote ?"""
from cale_portes import *
from scipy.spatial import cKDTree
S = charge(["FUSELAGE"], {}); F = [("bande sous le bord", "PORTE_CABINE_MESH", (.584, -.489, -5.348), 97, .20), ("retour avant", "PORTE_CABINE_MESH", (.636, -.438, -5.020), 97, .12), ("nervure avant", "PORTE_CABINE_MESH", (.700, -.542, -5.063), 110, .15), ("interieur carenage fixe", "FUSELAGE_MESH", (.603, -.572, -5.105), 213, .15), ("appret carenage fixe", "FUSELAGE_MESH", (.499, -.552, -5.097), 155, .10)]
for n, nd_, c0, g0, R in F:
    print("--", n); choix = None
    for liv in (None, "BLANC_NEUTRE", "NOIR_INTEGRAL", "RAYSTUDIO_N530VX", "CONE_NOIR"):
        L_ = []
        for s in S:
            if s["noeud"] != nd_ or s["albd"] is None: continue
            c = s["V"].mean(1); d = np.linalg.norm(c - np.array(c0), axis=1); k = np.nonzero(d < R)[0]
            if not len(k): continue
            A = np.linalg.norm(np.cross(s["V"][k][:, 1] - s["V"][k][:, 0], s["V"][k][:, 2] - s["V"][k][:, 0]), axis=1) / 2; uv = s["UV"][k].mean(1); t = lis(tex(s["albd"], None), uv)[:, :3] * 255; m = np.abs(t.mean(1) - g0) < 14      # faces reperees dans la base
            if m.any(): t2 = lis(tex(s["albd"], liv), uv[m])[:, :3] * 255; co = tex(s["comp"], liv); o = lis(co, uv[m]) if co is not None else np.ones((m.sum(), 3)); L_.append((A[m], t2, o))
        if L_: A = np.concatenate([x[0] for x in L_]); t = np.concatenate([x[1] for x in L_]); o = np.concatenate([x[2] for x in L_]); print("   %-18s %4d faces %6.1f cm2  teinte %s  rugosite %.2f metal %.2f" % (liv or "base", len(A), A.sum() * 1e4, (t * A[:, None]).sum(0).__truediv__(A.sum()).round().astype(int), (o[:, 1] * A).sum() / A.sum(), (o[:, 2] * A).sum() / A.sum()))
B = cKDTree(np.load(ICI + "jours.npz")["P"]); P_ = charge(["POSTE"], {}); V = [(s["noeud"], s["V"].mean(1).astype(float)) for s in P_]; print("POSTE :", sum(len(v) for n, v in V), "triangles ; au plus pres du bord de la porte pilote : %.0f cm" % (100 * min(B.query(v)[0].min() for n, v in V)))
print("   pieces a moins de 15 cm :", sorted({n for n, v in V if (B.query(v)[0] < .15).any()})[:20])
