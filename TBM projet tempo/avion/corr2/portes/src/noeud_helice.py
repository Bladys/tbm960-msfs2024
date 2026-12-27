# -*- coding: utf-8 -*-
"""Accrochage de l'helice inclinee : ecrit le modele commun et regle les deux fichiers cfg qui en dependent.
python noeud_helice.py <dossier Rays_TBM960_Nez>

L'axe de l'helice du TBM 960 est tourne vers la droite et vers le bas (cotes.py, LACET_AXE et PIQUE_AXE). Le modele de l'helice reste droit dans son propre
repere : c'est le noeud TBM960_AXE_HELICE du modele commun, incline, qui le porte. Un module accroche a un noeud suit sa place et son orientation, et
attach_offset se compte alors depuis ce noeud [D] page attached_objects.cfg.
Repli si l'helice n'apparait pas a sa place dans le simulateur : retirer attach_to_node, remettre attach_offset=0,0,-1.10 (helice droite)."""
import json, os, re, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import cotes as C

Z_REF = -1.10                                        # origine des modules, en metres depuis la reference de l'avion (comme attach_offset des autres modules)
NOEUD = "TBM960_AXE_HELICE"


def quaternion(R):
    """(x, y, z, w) d'une rotation proche de l'identite."""
    w = .5 * np.sqrt(1 + np.trace(R)); return [float(v) for v in ((R[2, 1] - R[1, 2]) / (4 * w), (R[0, 2] - R[2, 0]) / (4 * w), (R[1, 0] - R[0, 1]) / (4 * w), w)]


def modele():
    """glTF du modele commun : deux noeuds vides, sans maillage. Repere : x a gauche, y en haut, z vers le nez, en metres."""
    M = C.calage(); t = M[:3, 3] * .0254 + np.array([0, 0, Z_REF]); n = lambda nom, **k: {"extensions": {"ASOBO_unique_id": {"id": nom}}, "name": nom, **k}
    return {"asset": {"extensions": {"ASOBO_normal_map_convention": {"tangent_space_convention": "DirectX"}}, "version": "2.0"}, "extensionsUsed": ["ASOBO_normal_map_convention", "ASOBO_unique_id"], "scene": 0,
            "scenes": [{"name": "Scene", "nodes": [0]}],
            "nodes": [n("TBM960_ORIGINE", children=[1]), n(NOEUD, translation=[round(float(v), 7) for v in t], rotation=[round(v, 8) for v in quaternion(M[:3, :3])])]}


def remplace(p, a, b, note):
    s = open(p, encoding="utf-8", newline="").read(); nl = "\r\n" if "\r\n" in s else "\n"; s = s.replace("\r\n", "\n"); k = len(re.findall(a, s, re.M)); assert k == 1, (os.path.basename(p), note, k)
    open(p, "w", encoding="utf-8", newline="").write(re.sub(a, lambda m: b, s, count=1, flags=re.M).replace("\n", nl)); print("%-24s %s" % (os.path.basename(p), note))


if __name__ == "__main__":
    R = sys.argv[1]; json.dump(modele(), open(os.path.join(R, "common", "model", "TBM960_ORIGINE.gltf"), "w", encoding="utf-8", newline="\n"), indent=1); print("TBM960_ORIGINE.gltf      noeuds TBM960_ORIGINE et", NOEUD)
    p = os.path.join(R, "presets", "Rays", "TBM960_Nez", "config", "attached_objects.cfg"); bloc = '(attachment_file="model/TBM960_HELICE.xml"\nattach_to_model="exterior"\nattach_to_model_minsize=0\n)attach_offset=0,0,-1.10\n'
    if NOEUD not in open(p, encoding="utf-8").read():
        remplace(p, re.escape(bloc[1:bloc.index(")")]) + re.escape(bloc[bloc.index(")") + 1:]), bloc[1:bloc.index(")")] + '; axe incline de %g degres a droite et %g vers le bas : le module suit ce noeud du modele commun, place et orientation\nattach_to_node="%s"\nattach_offset=0,0,0\n' % (C.LACET_AXE, C.PIQUE_AXE, NOEUD), "helice accrochee au noeud incline")
    p = os.path.join(R, "common", "config", "engines.cfg")
    if "ThrustAnglesPitchHeading.0=0, 0 " in open(p, encoding="utf-8").read():
        remplace(p, r"^ThrustAnglesPitchHeading\.0=0, 0 .*$", "ThrustAnglesPitchHeading.0=%.1f, %.1f      ; tangage (negatif : vers le bas), lacet (positif : vers la droite) ; axe mesure sur cinq avions photographies, a 0,4 degre pres [E]" % (-C.PIQUE_AXE, C.LACET_AXE), "poussee dans l'axe de l'helice")
