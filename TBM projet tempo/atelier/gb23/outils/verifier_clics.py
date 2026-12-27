# -*- coding: utf-8 -*-
"""Boîtes de clic du fichier exporté comparées aux pièces qu'elles commandent, dans l'état où elles servent (numpy seul, lecture seule).
Donne la part de la surface de la pièce contenue dans ses boîtes et les boîtes de commandes différentes qui se touchent alors qu'elles sont actives ensemble.
    FAMILLE=gb23 python verifier_clics.py <dossier model>        code 1 si une boîte manque ou ne couvre pas sa pièce"""
import sys, os, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "commun"))
import chemin, comportements_gb23 as CG
import numpy as np
from verifier_export import G
from verifier_pente import mondes

D = sys.argv[1]; mal = 0
# capot et timon : boîtes posées là où la main les prendrait (flancs et dessus du capot, haut du timon), pas sur toute la pièce ; roue avant : la partie qui dépasse de la fourche
QUI = (("CAPOT fermé", ("CLIC_CAPOT_G", "CLIC_CAPOT_D", "CLIC_CAPOT_DESSUS"), "CAPOT_MESH", {}, .20), ("CAPOT ouvert", ("CLIC_CAPOT_LEVE",), "CAPOT_MESH", {"GPU_CAPOT": 100, "GPU_TIMON": 100}, .40), ("TIMON dressé", ("CLIC_TIMON_DRESSE",), "TIMON_MESH", {}, .25), ("TIMON baissé", ("CLIC_TIMON_BAISSE",), "TIMON_MESH", {"GPU_TIMON": 100}, .25), ("CLE", ("CLIC_CLE",), "CLE_MESH", {}, .80), ("28 V", ("CLIC_DC",), "BOUTON_DC_MESH", {}, .95), ("400 Hz", ("CLIC_AC",), "BOUTON_AC_MESH", {}, .95),
       ("RESET", ("CLIC_RESET",), "BOUTON_RESET_MESH", {}, .95), ("ARRET D'URGENCE", ("CLIC_ARRET",), "ARRET_URGENCE_MESH", {}, .60), ("CABLE", ("CLIC_CABLE",), None, {}, 0), ("ROUE arrière gauche", ("CLIC_ROUE_ARG",), "ROUE_AR_G_MESH", {}, .95), ("ROUE arrière droite", ("CLIC_ROUE_ARD",), "ROUE_AR_D_MESH", {}, .95), ("ROUE avant", ("CLIC_ROUE_AV",), "ROUE_AV_MESH", {}, .60))
xml = open(os.path.join(D, "TBM960_GROUPE_PARC.xml"), encoding="utf-8").read()
for q in range(3):
    g = G(os.path.join(D, "TBM960_GROUPE_PARC_LOD%d.gltf" % q)); print("niveau", q); B = {}

    def pts(nom, etat, tri=False):
        """sommets dans le repère du chariot ; tri : centres et aires des triangles"""
        i = g.id[nom]; W = mondes(g, etat); M = np.linalg.inv(W[g.id["CHARIOT"]]) @ W[i]; X, C, S = [], [], []
        for p in g.j["meshes"][g.N[i]["mesh"]]["primitives"]: x = g.acc(p["attributes"]["POSITION"]).astype(float) @ M[:3, :3].T + M[:3, 3]; q = x[g.acc(p["indices"])[:, 0].astype(int).reshape(-1, 3)]; X.append(x); C.append(q.mean(1)); S.append(np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1) / 2)
        return (np.vstack(X), np.vstack(C), np.concatenate(S)) if tri else np.vstack(X)
    for nom, boites, piece, etat, seuil in QUI:
        absent = [b for b in boites if b not in g.id or "mesh" not in g.N[g.id[b]]]; muet = [b for b in boites if "<IN_BASE_NAME>%s<" % b not in xml or "<NODE_ID>%s<" % b not in xml]
        if absent or muet: mal += 1; print("  ECHEC  %-20s boîte absente : %s ; sans commande ou sans visibilité : %s" % (nom, absent, muet)); continue
        L = [(lambda X: (X.min(0), X.max(0)))(pts(b, {})) for b in boites]
        for b, (a, z) in zip(boites, L): B[b] = (nom, a, z)
        if piece is None: print("  ok     %-20s x %.0f..%.0f  h %.0f..%.0f  a %.0f..%.0f mm" % (nom, *np.stack(L[0], 1).ravel() * 1000)); continue
        if piece not in g.id: print("  --     %-20s pièce fondue dans son père à ce niveau" % nom); continue
        X, Y, S = pts(piece, etat, True); k = np.zeros(len(Y), bool)
        for a, z in L: k |= ((Y > a - 1e-4) & (Y < z + 1e-4)).all(1)
        k = float(S[k].sum() / S.sum()); bon = k >= seuil; mal += not bon; c = np.stack([X.min(0), X.max(0)], 1) * 1000; print("  %-6s %-20s %3.0f %% de la pièce dans ses boîtes ; pièce x %.0f..%.0f h %.0f..%.0f a %.0f..%.0f ; boîtes %s" % ("ok" if bon else "ECHEC", nom, 100 * k, *c.ravel(), " + ".join("x %.0f..%.0f h %.0f..%.0f a %.0f..%.0f" % tuple(np.stack(l, 1).ravel() * 1000) for l in L)))
    N = list(B)
    for i, a in enumerate(N):
        for b in N[i + 1:]:
            if B[a][0].split()[0] == B[b][0].split()[0] and "ROUE" not in a or {a, b} == {"CLIC_CAPOT_LEVE", "CLIC_TIMON_DRESSE"}: continue      # capot ouvert, le timon est toujours baissé
            c = np.minimum(B[a][2], B[b][2]) - np.maximum(B[a][1], B[b][1])
            if (c > .002).all(): print("         %s et %s se recouvrent de %s mm" % (a, b, np.round(c * 1000).astype(int).tolist()))
print("RESULTAT :", "toutes les boîtes sont en place" if not mal else "%d défauts" % mal); sys.exit(1 if mal else 0)
