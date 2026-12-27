# -*- coding: utf-8 -*-
"""Cuit les textures du train avant depuis train1.blend : T (jambe et mecanisme), S (puits, trappes, attaches), R (roue).
blender --background --python cuire_train.py -- <dossier de travail> [lettres] [cartes, par exemple AO,FINITION]        ATLAS=1024 pour un essai rapide

L'occlusion se cuit par ensemble qui bouge d'un bloc : une piece mobile ne garde pas l'ombre d'une voisine qu'elle quitte."""
import sys, os, json
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import cuisson as CU

ARGS = sys.argv[sys.argv.index("--") + 1:]; D = ARGS[0]; LETTRES = ARGS[1] if len(ARGS) > 1 else "TSR"; PASSES = ARGS[2].split(",") if len(ARGS) > 2 else None
bpy.ops.wm.open_mainfile(filepath=os.path.join(D, "train1.blend")); CU.prepare(D, json.loads(bpy.context.scene["decors"]))
JEUX = dict(T=("train", CU.TA), S=("soute", CU.TA), R=("roue", CU.TA // 2)); TOUT = [o for o in bpy.data.objects if o.type == "MESH" and len(o.data.polygons)]
JAMBE = {"JAMBE", "TOURNANT", "COULISSANT", "COMPAS_HAUT", "COMPAS_BAS"}


def ensemble(o):
    """Pieces cuites ensemble : la jambe entiere, la roue seule, chaque trappe, le reste avec le puits."""
    g = o["os"]; return "JAMBE" if g in JAMBE else "ROUE" if g == "ROUE" else g if g in ("PORTE_G", "PORTE_D") else "VERIN" if g.startswith("VERIN") else "FIXE"


for L in LETTRES:
    nom, taille = JEUX[L]; objs = [o for o in TOUT if o["atlas"] == L]; lots = []
    for e in sorted({ensemble(o) for o in objs}):
        lots.append(([o for o in objs if ensemble(o) == e], [o for o in TOUT if ensemble(o) == e and not o.name.startswith("PHARE_GLACE")]))
    if objs:
        CU.jeu(D, nom, taille, objs, lots, 2.0 if L == "R" else 3.0, PASSES or ("COULEUR", "ORM", "NORMALE", "AO", "FINITION"))
print("cuisson finie en %.0f s" % (CU.time.time() - CU.T0))
