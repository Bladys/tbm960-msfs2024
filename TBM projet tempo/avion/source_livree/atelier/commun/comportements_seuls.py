# -*- coding: utf-8 -*-
"""Reecrit les comportements des modeles d'une famille sans refaire l'export : noms des noeuds et des animations lus dans le glTF du niveau 0.
FAMILLE=<famille> python comportements_seuls.py <dossier model> [modele ...]"""
import sys, os, json, importlib
import chemin, famille as FA, comportements

D = sys.argv[1]; CF = importlib.import_module("comportements_" + FA.NOM); L = sys.argv[2:] or list(FA.MODELES)
for m in L:
    noeuds, anims = set(), set()
    g = json.load(open(os.path.join(D, m + "_LOD0.gltf"), encoding="utf-8")); noeuds |= {n["name"] for n in g["nodes"] if "name" in n}; anims |= {a["name"] for a in g.get("animations", [])}
    comportements.MODELES[m] = CF.texte(m, noeuds, anims); comportements.inscrit(D, (m,)); print(m, len(noeuds), "noeuds,", len(anims), "animations : comportements reecrits")
