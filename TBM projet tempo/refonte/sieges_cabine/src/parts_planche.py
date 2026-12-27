# -*- coding: utf-8 -*-
"""Part de la planche CKP_SIEGES prise par chaque groupe de pieces (surface dans l'image), et surface reelle."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from lumiere import *
S = charge(["COCKPIT"], scene.FERME, lambda n, m: m == "CKP_SIEGES"); G = {}
def groupe(n):
    if n.endswith("_ASSISE"): return "assises"
    if n.endswith("_DOSSIER"): return "dossiers"
    if n.startswith("SIE_005"): return "socles"
    if n.startswith(("SIE_012", "SIE_013")): return "harnais, boucles"
    if n.startswith("SIE_006"): return "accoudoirs"
    if n.startswith(("SIE_001", "SIE_002", "SIE_003", "SIE_004")): return "poignees, chauffage"
    if n.startswith("SIE_0"): return "masques, coupelles"
    return n
for s in S:
    u = s["UV"]; a, b = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]; au = abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum() / 2; ar = np.linalg.norm(np.cross(s["V"][:, 1] - s["V"][:, 0], s["V"][:, 2] - s["V"][:, 0]), axis=1).sum() / 2; g = G.setdefault(groupe(s["noeud"]), [0, 0., 0.]); g[0] += len(u); g[1] += au; g[2] += ar
for k, (n, au, ar) in sorted(G.items(), key=lambda q: -q[1][1]): print("%-22s %6d t  %.3f de la planche  %.2f m2  %.2f px/mm" % (k, n, au, ar, 4096 * np.sqrt(au / ar) / 1000))
print("total", sum(g[0] for g in G.values()), sum(g[1] for g in G.values()))
