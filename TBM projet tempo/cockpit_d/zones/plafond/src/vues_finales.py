# -*- coding: utf-8 -*-
"""vues_finales.py : images de la forme basse livree avec ses trois cartes. Options apres -- : diag (liste les images et leur etat), vues voulues (tete, disj, panneau, plafond, bouche), petit."""
import os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); ARG = sys.argv[sys.argv.index("--") + 1:]; sys.argv = [sys.argv[0], "--"]
import bpy
bpy.ops.wm.open_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "travail", "cuit.blend"))
import construit as K
from forme import *
import rendu as RE, plafonnier as F, voute as V
F.finitions()
for o in list(coll("HAUT").objects): bpy.data.objects.remove(o)
m = MA.texturee("CKP_PLAFOND", dossier("plafond", "sortie", "texture"))
for i in bpy.data.images: print("IMAGE", i.name, i.source, repr(i.filepath), tuple(i.size), i.has_data, i.colorspace_settings.name, "utilisateurs", i.users)
print("MATIERES", [(x.name, x.users) for x in bpy.data.materials]); print("NOEUDS", [(n.name, n.image and n.image.name) for n in m.node_tree.nodes if n.type == "TEX_IMAGE"])
K.plafond_essai(); petit = "petit" in ARG; V_ = [a for a in ARG if a not in ("diag", "petit")]; t = (960, 540) if petit else (1280, 720); e = 24 if petit else 64
if [v for v in V_ if v not in ("tete", "disj")]: K.vues("bas", [v for v in V_ if v not in ("tete", "disj")], t, e)
if "disj" in V_: K.vues("bas", ["disj"], (1080, 1080), e)
if "tete" in V_:
    MA.habille(); RE.prepare("studio", e, t); RE.montre(False); K.cache_lum(); RE._camera(np.array([11.4, 25.2, -135.0]), np.array([3.6, 30.9, -133.6]), 104, haut=(0, 0, -1), d_lum=.5); RE.fait(os.path.join(K.IM, "tete_bas.png")); print("tete faite")
print("VUES FINIES")
