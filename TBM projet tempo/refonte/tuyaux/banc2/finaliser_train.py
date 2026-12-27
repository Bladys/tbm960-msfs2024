# -*- coding: utf-8 -*-
"""Fichier maitre du train avant : materiaux MSFS 2024, noeuds articules et animes, lumieres et camera.
blender --background --python finaliser_train.py -- <dossier de travail> <dossier du projet>

Ligne de temps du fichier obtenu (reperes poses) : 0 rentre, 200 sorti roue pendante, 337 avion pose, 400 amortisseur a fond, puis 420 a 560 braquage a gauche, a droite, et un tour de roue."""
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Matrix
import msfs, presentation as PR, cotes_train as K, mouvement_train as MV
from exportation import vers_blender, repos

T, PROJET = sys.argv[-2], sys.argv[-1]; msfs.active(); bpy.ops.wm.open_mainfile(filepath=os.path.join(T, "train1.blend")); SC = bpy.context.scene; TEX = os.path.join(PROJET, "texture"); M = msfs.materiaux_train(TEX)
for o in [x for x in bpy.data.objects if x.name.startswith("CACHE_")]: bpy.data.objects.remove(o)          # faces que personne ne voit : elles n'ont servi qu'a la cuisson des ombres


def separe(o, fin, suffixe, lettre, libelle):
    """Range dans un nouvel objet les faces d'une finition : glace et diodes du phare ont leur propre materiau."""
    i = [k for k, m in enumerate(o.data.materials) if m.name in fin]; n = sum(p.material_index in i for p in o.data.polygons)
    if not n:
        return
    if n == len(o.data.polygons):
        o["atlas"] = lettre; return
    q = o.copy(); q.data = o.data.copy(); o.users_collection[0].objects.link(q); q.name = o.name + suffixe; q.data.name = q.name; q["libelle"] = libelle; q["atlas"] = lettre
    for ob, garde in ((o, False), (q, True)):
        bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.material_index in i) != garde], context="FACES"); bm.to_mesh(ob.data); bm.free(); ob.data.update()


for o in [x for x in bpy.data.objects if x.type == "MESH"]:
    separe(o, ("phare_glace",), "_GLACE", "V", "Glace du phare"); separe(o, ("phare_optique", "phare_filet", "phare_facette", "phare_fond", "phare_diode"), "_DIODES", "L", o["libelle"])
if "PHARE_OPTIQUES" in bpy.data.objects: bpy.data.objects["PHARE_OPTIQUES"]["libelle"] = "Monture noire des huit optiques du phare"
for o in [x for x in bpy.data.objects if x.type == "MESH" and len(x.data.polygons)]:
    me = o.data; fin = [1 if m.name.startswith("decor_") else 0 for m in me.materials]; mi = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi)
    me.attributes.new("sorte", "INT", "FACE").data.foreach_set("value", np.array(fin, np.int32)[mi]); us = sorted({p.material_index for p in me.polygons}); o["finitions"] = "|".join(me.materials[k].name for k in us)
    me.materials.clear(); me.materials.append(M[o["atlas"]]); me.polygons.foreach_set("material_index", [0] * len(me.polygons)); me.update()
    for l in [l.name for l in me.uv_layers if l.name != "UVMap"]:
        me.uv_layers.remove(me.uv_layers[l])
    for a in [a.name for a in me.attributes if a.name in ("prim", "ilot")]:
        me.attributes.remove(me.attributes[a])
    msfs.couleur_blanche(me)
for m in list(bpy.data.materials):
    if m.name not in {x.name for x in M.values()}:
        bpy.data.materials.remove(m)

# ------------------------------------------------------------------ noeuds articules : toutes les poses sont calculees, aucune contrainte
art = bpy.data.collections.new("ARTICULATIONS"); SC.collection.children.link(art); R, VIDES = {"FIXE": Matrix()}, {"FIXE": None}
for g, (parent, anim, p, z, x) in MV.NOEUDS.items():
    R[g] = repos(p, x, z)
for g, (parent, anim, p, z, x) in MV.NOEUDS.items():
    h = bpy.data.objects.new("AXE_" + g, None); h.empty_display_type = "ARROWS"; h.empty_display_size = .06; h.rotation_mode = "QUATERNION"; art.objects.link(h); VIDES[g] = h
    if VIDES[parent]:
        h.parent = VIDES[parent]; h.matrix_parent_inverse = Matrix()


def locale(g, E):
    p = MV.NOEUDS[g][0]; W = vers_blender(E[g]) @ R[g]; return W if p == "FIXE" else (vers_blender(E[p]) @ R[p]).inverted() @ W


# image du fichier maitre -> etat : relevage et amortisseur, puis demonstration du braquage et de la roue, avion pose
def scene(i):
    if i <= MV.IMAGES:
        return MV.etat_image("G", i)
    if i <= 410:
        return K.etat(1.0, K.ECRASEMENT * (1 - (i - 400) / 10), 0, 0)
    if i <= 520:
        u = (i - 410) / 110; return K.etat(1.0, 0.0, 28 * math.sin(2 * math.pi * u), 0)
    return K.etat(1.0, 0.0, 0, 360 * (i - 520) / 40)


FIN = 560
for g, h in VIDES.items():
    if h is None:
        continue
    der = None
    for i in list(range(0, 201, 2)) + list(range(204, 401, 4)) + list(range(402, 521, 2)) + list(range(525, FIN + 1, 5)):
        L = locale(g, scene(i)); q = L.to_quaternion(); q = -q if der is not None and der.dot(q) < 0 else q; der = q; h.location, h.rotation_quaternion = L.translation, q; h.keyframe_insert("location", frame=i); h.keyframe_insert("rotation_quaternion", frame=i)
from squelette import courbes
for a in bpy.data.actions:
    for c in courbes(a):
        for k in c.keyframe_points:
            k.interpolation = "LINEAR"
for o in [x for x in bpy.data.objects if x.type == "MESH"]:
    if o["os"] != "FIXE":
        o.parent = VIDES[o["os"]]; o.matrix_parent_inverse = R[o["os"]].inverted(); o.matrix_basis = Matrix()
for n, i in (("RENTRE", 0), ("SORTI", 200), ("AVION_POSE", round(MV.STATIQUE)), ("COMPRIME", 400), ("BRAQUAGE", 410), ("ROUE", 520)):
    SC.timeline_markers.new(n, frame=i)
SC.frame_start, SC.frame_end = 0, FIN; SC.render.fps, SC.render.fps_base = 30, 1.0; SC.frame_set(410); bpy.context.view_layer.update()
ec = max(max(abs(x) for r in (o.matrix_world - Matrix()) for x in r) for o in bpy.data.objects if o.type == "MESH"); print("ecart de repos le plus grand, avion pose : %.2e m" % ec); assert ec < 2e-4
# les poses recomposees doivent redonner la cinematique, y compris quand deux mouvements se combinent
pire = 0.0
for i in (0, 37, 120, 163, 200, 300, 400, 437, 492, 540):
    SC.frame_set(i); bpy.context.view_layer.update(); E = scene(i)
    for g, h in VIDES.items():
        if h: pire = max(pire, max(abs(x) for r in (h.matrix_world - vers_blender(E[g]) @ R[g]) for x in r))
print("ecart de pose le plus grand : %.2e m" % pire); SC.frame_set(410)
c = np.array([0, -.70, -1.55]); PR.installe((-2.3, 0.0, -.55), (0, 1.50, -.75), 42, (0, 1.5, -.7), 1.0); PR.enregistre(os.path.join(PROJET, "TBM960_TRAIN.blend"))
