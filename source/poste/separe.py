# -*- coding: utf-8 -*-
"""Etape 1 : separe les pieces du poste. separe(q) rend le document du fuselage allege et, par noeud, les tableaux retires (metres, repere du modele)."""
import os, sys
import numpy as np
from composantes import charge, soude, composantes, D as DM
from pieces import PQ, E0
from gltf_ecrit import Doc, garde
ICI = os.path.dirname(os.path.abspath(__file__)); SF = os.path.join(ICI, "..", "sortie", "fuselage")

def separe(q):
    m, cle, X, I, k = charge(q); d = Doc("%s/TBM960_FUSELAGE_LOD%d.gltf" % (DM, q)); j = d.j; ni = cle[0]; assert j["nodes"][ni]["name"] == "CABINE_MESH" and "translation" not in j["nodes"][ni]
    prim = j["meshes"][j["nodes"][ni]["mesh"]]["primitives"][0]; nom_de = np.full(k.max() + 1, -1); noms = list(PQ[q]); T0 = len(k)
    for i, n in enumerate(noms):
        for c in PQ[q][n]: assert nom_de[c] < 0, (n, c); nom_de[c] = i
    q_t = nom_de[k]; at = {a: d.D[v].copy() for a, v in prim["attributes"].items()}; J = d.D[prim["indices"]].reshape(-1, 3).astype(np.int64).copy(); P = {}
    for i, n in enumerate(noms): t = J[q_t == i]; u, inv = np.unique(t, return_inverse=True); P[n] = {"CABINE": ({a: x[u] for a, x in at.items()}, inv.reshape(-1, 3))}
    garde(d, prim, q_t < 0); compte = {"cabine": (T0, int((q_t < 0).sum()), int((q_t >= 0).sum()))}
    # pare-soleil : un film par cote
    N = {n["name"]: n for n in j["nodes"]}; ps = N.get("CABINE_PARE_SOLEIL")
    if ps is not None:
        assert "translation" not in ps and "rotation" not in ps; pr = j["meshes"][ps["mesh"]]["primitives"]; assert len(pr) == 1; pr = pr[0]; at = {a: d.D[v].copy() for a, v in pr["attributes"].items()}; J = d.D[pr["indices"]].reshape(-1, 3).astype(np.int64); g = at["POSITION"][J][:, :, 0].mean(1) > 0
        for n, c in (("POSTE_PARE_SOLEIL_G", g), ("POSTE_PARE_SOLEIL_D", ~g)): u, inv = np.unique(J[c], return_inverse=True); P[n] = {"FILM": ({a: x[u] for a, x in at.items()}, inv.reshape(-1, 3))}
        compte["pare_soleil"] = (len(J), 0, len(J)); d.retire_noeuds(["CABINE_PARE_SOLEIL"])
    # etiquettes des pieces mobiles ou lumineuses
    if q == 0:
        n = [n for n in j["nodes"] if n["name"] == "FUSELAGE_MESH"][0]; pr = [p for p in j["meshes"][n["mesh"]]["primitives"] if j["materials"][p["material"]]["name"] == "TBM960_ETIQUETTES"]; assert len(pr) == 1 and "translation" not in n; pr = pr[0]
        at = {a: d.D[v].copy() for a, v in pr["attributes"].items()}; J = d.D[pr["indices"]].reshape(-1, 3).astype(np.int64).copy(); s = soude(at["POSITION"].astype(float), 1e-6); c = np.unique(composantes(s[J], s.max() + 1), return_inverse=True)[1].reshape(-1); T = at["POSITION"][J] / .0254; r = np.zeros(len(J), bool)
        for n, (a, b) in E0.items():
            ok = np.zeros(c.max() + 1, bool)
            for z in range(c.max() + 1): t = T[c == z].reshape(-1, 3); ok[z] = (t.min(0) >= a).all() and (t.max(0) <= b).all()
            z = ok[c]; assert z.any(), n; u, inv = np.unique(J[z], return_inverse=True); P.setdefault(n, {})["ETIQUETTE"] = ({a: x[u] for a, x in at.items()}, inv.reshape(-1, 3)); r |= z
        garde(d, pr, ~r); compte["etiquettes"] = (len(J), int((~r).sum()), int(r.sum()))
    d.purge(); return d, P, compte

if __name__ == "__main__":
    for q in range(5): d, P, c = separe(q); d.ecrit(os.path.join(SF, "TBM960_FUSELAGE_LOD%d.gltf" % q)); print(q, c, len(P), "noeuds", d.j["buffers"])
