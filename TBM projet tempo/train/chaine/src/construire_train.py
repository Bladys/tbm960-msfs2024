# -*- coding: utf-8 -*-
"""Construit le fichier maitre du train avant du TBM 960 (toutes les pieces dans l'etat statique : sorti, avion pose, roue droite).
blender --background --python construire_train.py -- <dossier de travail> [brut] [modules=corps,phare,...] [nom=train0.blend]
brut : pas de rangement des UV ; matieres d'apercu, pour les controles de forme."""
import sys, os, math, json, time, importlib
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from geo import *
import cotes_train as K
import atlas as AT
from finitions import F

ARGS = sys.argv[sys.argv.index("--") + 1:]; SORTIE = ARGS[0]; BRUT = "brut" in ARGS[1:]; OPT = dict(a.split("=", 1) for a in ARGS[1:] if "=" in a); T0 = time.time()
ATLAS = (("T", "TRAIN", 4096), ("S", "SOUTE", 4096), ("R", "ROUE", 2048)); TOUS = "corps phare bas roue verin direction trappes soute".split(); MODULES = OPT["modules"].split(",") if "modules" in OPT else TOUS
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
SC = bpy.context.scene; PIECES = []; DECORS = []


def collection(nom):
    c = bpy.data.collections.get(nom)
    if c is None:
        c = bpy.data.collections.new(nom); SC.collection.children.link(c)
    return c


def enregistre(d, module):
    """d : dict(p=Piece ou objet, nom, os_, libelle, ref, eclate=(0,0,0), atlas="T", densite=1.0, coupe=0)"""
    p = d["p"]; o = p if hasattr(p, "data") else objet(p, d["nom"], angle=getattr(p, "angle", 35.0)); assert d["os_"] in K.GROUPES, (d["nom"], d["os_"]); assert d["nom"] not in {x.name for x in PIECES}, "nom en double " + d["nom"]
    o.name = d["nom"]; o.data.name = d["nom"]
    for c in list(o.users_collection):
        c.objects.unlink(o)
    collection("TRAIN").objects.link(o); inconnues = [m.name for m in o.data.materials if m.name not in F]; assert not inconnues, (d["nom"], "finitions inconnues", inconnues)
    o["groupe"] = "TRAIN"; o["os"] = d["os_"]; o["libelle"] = d["libelle"]; o["ref"] = str(d.get("ref", "")); o["repere"] = "helice"; o["eclate"] = [float(x) for x in d.get("eclate", (0, 0, 0))]; o["atlas"] = d.get("atlas", "T"); o["densite"] = float(d.get("densite", 1.0)); o["coupe"] = int(d.get("coupe", 0)); o["module"] = module
    o["niv"] = int(d.get("niv", 0))                                            # dernier niveau de detail ou la piece existe encore : 0 = automatique, 1 = le plus fin seulement, 5 = tous
    for k in ("ouvert", "creux"):
        if d.get(k): o[k] = 1
    PIECES.append(o); return o


for m in MODULES:
    if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pieces_train_%s.py" % m)):
        print("module absent :", m); continue
    t = time.time(); mod = importlib.import_module("pieces_train_" + m); L = mod.pieces(); n = 0
    for d in L:
        o = enregistre(d, m); o.data.calc_loop_triangles(); n += len(o.data.loop_triangles)
    DECORS += [dict(d, module=m) for d in getattr(mod, "DECORS", [])]; print("module %-10s %3d objets %7d triangles  %.1f s" % (m, len(L), n, time.time() - t), flush=True)

# ------------------------------------------------------------------ plaques et etiquettes : objets a part, avec la meme articulation que leur piece porteuse
from formes import repere
for d in DECORS:
    o = bpy.data.objects.get(d["sur"])
    if o is None:
        print("decor sans piece porteuse :", d["nom"], d["sur"]); continue
    q = AT.pose_decor(o, d, repere(d["o"], d["n"], d["x"])); q.name = "ETIQUETTE_" + d["nom"].upper(); q.data.name = q.name
    for c in list(q.users_collection):
        c.objects.unlink(q)
    collection("TRAIN").objects.link(q)
    for k in ("groupe", "os", "repere", "eclate", "atlas"):
        q[k] = o[k]
    q["libelle"] = d.get("libelle", "Étiquette"); q["ref"] = d.get("ref", ""); q["densite"] = 1.0; q["coupe"] = 0; q["module"] = d["module"]; q["decor"] = d["nom"]; PIECES.append(q)


def matieres_apercu():
    """Matieres simples d'apres finitions.py, pour les rendus de controle."""
    for m in bpy.data.materials:
        m.use_nodes = True; b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b is None:
            continue
        if m.name in F:
            c, r, me = F[m.name][:3]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = me
        elif m.name.startswith("decor_"):
            f = os.path.join(SORTIE, "decors", m.name[6:] + ".png"); f = f if os.path.exists(f) else os.path.join(os.path.dirname(os.path.abspath(__file__)), "decors", m.name[6:] + ".png")
            if os.path.exists(f):
                t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f); u = m.node_tree.nodes.new("ShaderNodeUVMap"); u.uv_map = "DECOR"; m.node_tree.links.new(u.outputs[0], t.inputs[0]); m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .35


bilan = {}
for o in PIECES:
    o.data.calc_loop_triangles(); bilan[o["os"]] = bilan.get(o["os"], 0) + len(o.data.loop_triangles)
print("triangles", bilan, "total", sum(bilan.values())); print("plus lourds", sorted(((len(o.data.loop_triangles), o.name) for o in PIECES), reverse=True)[:12])
if BRUT:
    matieres_apercu()
else:
    # ------------------------------------------------------------------ UV : un atlas par famille ; normales ponderees, sauf pour les fonderies qui portent deja les leurs
    for o in PIECES:
        if len(o.data.polygons) and o.get("normales") != "champ" and "decor" not in o:
            AT.normales_ponderees(o)
    for lettre, nom, taille in ATLAS:
        lots = [(o, None) for o in PIECES if o["atlas"] == lettre and len(o.data.polygons)]
        if lots:
            cote = taille - (64 if lettre == "R" else 0); SC["ppi_" + lettre] = AT.range_atlas(nom, lots, 0, 0, cote, taille, marge_px=4, bavard=10)      # R : bande du haut reservee a la roue floue
    SC["decors"] = json.dumps([dict(nom=d["nom"], rug=d.get("rug", .34), met=d.get("met", 0.0)) for d in DECORS if bpy.data.objects.get("ETIQUETTE_" + d["nom"].upper())])
SC.unit_settings.system = "METRIC"; SC.unit_settings.length_unit = "MILLIMETERS"; SC["source"] = "Train avant du TBM 960"; os.makedirs(SORTIE, exist_ok=True); bpy.context.preferences.filepaths.save_version = 0
f = os.path.join(SORTIE, OPT.get("nom", "train0.blend" if BRUT else "train1.blend")); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); print("enregistre", f, "en %.1f s" % (time.time() - T0))
