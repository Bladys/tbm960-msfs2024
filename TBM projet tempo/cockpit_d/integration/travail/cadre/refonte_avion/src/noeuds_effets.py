# -*- coding: utf-8 -*-
"""Noeuds vides dont le jeu a besoin, ajoutes aux modeles deja exportes :
- air chaud des deux echappements, sur les niveaux de detail du capot ;
- CALES_POINT, sur la jambe avant : point de contact du pneu avec le sol, avion pose. La jambe est inclinee de 14,6 degres : ce noeud annule l'inclinaison,
  donc les cales qu'on y accroche sans aucun decalage sont d'aplomb, centrees sous la roue, et suivent l'essieu et la direction.
python noeuds_effets.py <dossier model>          paquet.py l'appelle aussi avant chaque copie. Sans effet si les noeuds y sont deja.

Repere des modeles : x a gauche, y en haut, z vers le nez, en metres, origine sur l'axe de l'helice. La documentation veut l'axe Y du noeud d'effet dans le sens d'emission.
Centres et directions des echappements tires du trace des tubes du capot (5 cm pres)."""
import glob, json, math, os, sys
import numpy as np
from gltf_np import Modele

NOEUDS = {"FX_ECH_G": ((.66, 0., -.74), 26.), "FX_ECH_D": ((-.64, -.01, -.81), -20.)}      # centre, angle vers l'exterieur a partir de l'arriere (degres, positif vers la gauche)
POSE = 20 / 3 * (1 + 1 / 1.46)                                                            # avion pose : seconde moitie de TRAIN_AVANT, amortisseur a 1/1,46 de sa course (point.0 de flight_model.cfg)
PENTE = -.005345                                                                          # sol vu de l'avion pose : il descend vers le nez (assiette de 0,31 degre)
RAYON = 6.40 * .0254 + .005                                                               # rayon du pneu avant sous charge ; 5 mm plus bas : l'avion pose est 7 mm plus haut que le calcul, mieux vaut des cales un peu enfoncees que flottantes


def quaternion(R):
    w = math.sqrt(max(0, 1 + R[0, 0] + R[1, 1] + R[2, 2])) / 2; return [round(float(x), 8) for x in ((R[2, 1] - R[1, 2]) / (4 * w), (R[0, 2] - R[2, 0]) / (4 * w), (R[1, 0] - R[0, 1]) / (4 * w), w)]


def echappements(p, j):
    racine = j["nodes"][j["scenes"][j.get("scene", 0)]["nodes"][0]]; assert racine["name"] == "TBM960_CAPOT" and not {"translation", "rotation", "scale", "matrix"} & set(racine), p; V = []
    for nom, (t, a) in NOEUDS.items():
        d = (math.sin(math.radians(a)), 0., -math.cos(math.radians(a))); k = math.sqrt(.5); q = [round(x, 8) for x in (d[2] * k, 0., -d[0] * k, k)]      # rotation d'un quart de tour qui amene Y sur d
        V.append((racine, {"extensions": {"ASOBO_unique_id": {"id": nom}}, "name": nom, "rotation": q, "translation": list(t)}))
    return V


def cales(p, j):
    m = Modele(p); n = [x["name"] for x in m.N]; W = m.mondes({"TRAIN_AVANT": POSE}); C, A = W[n.index("TRAIN_COULISSANT")], W[n.index("TRAIN_ROUE")][:3, 3]
    z = np.array([0, PENTE, 1.]); z /= np.linalg.norm(z); x = np.array([1., 0, 0]); y = np.cross(z, x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = x, y, z; M[:3, 3] = A - y * RAYON; L = np.linalg.inv(C) @ M
    return [(j["nodes"][n.index("TRAIN_COULISSANT")], {"extensions": {"ASOBO_unique_id": {"id": "CALES_POINT"}}, "name": "CALES_POINT", "rotation": quaternion(L[:3, :3]), "translation": [round(float(v), 6) for v in L[:3, 3]]})]


def ajoute(p):
    j = json.load(open(p, encoding="utf-8")); n = 0
    for parent, v in (echappements if "_CAPOT_" in os.path.basename(p) else cales)(p, j):
        i = next((i for i, x in enumerate(j["nodes"]) if x["name"] == v["name"]), None)
        if i is None: j["nodes"].append(v); parent.setdefault("children", []).append(len(j["nodes"]) - 1); n += 1
        elif j["nodes"][i] != v: j["nodes"][i] = v; n += 1
    if n:
        with open(p + ".neuf", "w", encoding="utf-8", newline="\n") as f: json.dump(j, f, ensure_ascii=False, separators=(",", ":"))
        os.replace(p + ".neuf", p)
    return n


def tout(dossier): return {os.path.basename(p): ajoute(p) for k in ("CAPOT", "TRAIN") for p in sorted(glob.glob(os.path.join(dossier, "TBM960_%s_LOD*.gltf" % k)))}


if __name__ == "__main__":
    for f, n in tout(sys.argv[1]).items(): print("%-26s %d noeud(s) ecrit(s)" % (f, n))
