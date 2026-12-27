# -*- coding: utf-8 -*-
"""Assemblage du nez complet : helice, moteur, entourage et capot dans TBM960_ENSEMBLE.blend. Les deux fichiers maitres ont la meme
origine (axe de l'helice, plan des pieds de pale) et les memes axes : rien n'est deplace.
Dans le fichier obtenu, l'objet COMMANDES porte PORTE_GAUCHE, PORTE_DROITE, BOUCHON_HUILE (0 a 100) et ROTATION_HELICE (degres).
Le pas des pales suit la ligne de temps : image = 90 - calage (petit pas 70, drapeau 4, inversion 99).
blender --background --python assembler.py -- <dossier du projet>"""
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import cotes as C, presentation as PR

PROJET = sys.argv[-1]; GROUPES = ["PALES", "MECANISME", "INTERNE", "CONE", "SQUELETTE"]
bpy.ops.wm.open_mainfile(filepath=os.path.join(PROJET, "TBM960_MOTEUR.blend")); SC = bpy.context.scene; deja = {g.name for g in bpy.data.node_groups}
with bpy.data.libraries.load(os.path.join(PROJET, "TBM960_HELICE.blend"), link=False) as (src, dst):
    assert set(GROUPES) <= set(src.collections), src.collections
    dst.collections = GROUPES
racine = bpy.data.collections.new("HELICE"); SC.collection.children.link(racine)
for c in dst.collections:
    racine.children.link(c)
SC.collection.children.unlink(racine); autres = list(SC.collection.children)                 # l'helice en tete de liste
for c in autres:
    SC.collection.children.unlink(c)
for c in [racine] + [c for c in autres if c.objects or c.children]:
    SC.collection.children.link(c)
for g in list(bpy.data.node_groups):                                                       # groupes de noeuds identiques dans les deux fichiers
    n = g.name[:-4]
    if g.name not in deja and g.name[-4:-3] == "." and n in deja:
        g.user_remap(bpy.data.node_groups[n])

# rotation de l'helice, de son cone et de l'arbre, sens horaire vu du poste de pilotage
cmd = bpy.data.objects["COMMANDES"]; cmd["ROTATION_HELICE"] = 0.0
cmd.id_properties_ui("ROTATION_HELICE").update(soft_min=0.0, soft_max=360.0, description="Rotation de l'hélice, du cône et de l'arbre, en degrés")
axe = bpy.data.objects.new("AXE_HELICE", None); axe.empty_display_type = "CIRCLE"; axe.empty_display_size = C.R_HELICE * .0254; bpy.data.collections["ARTICULATIONS"].objects.link(axe)
f = axe.driver_add("rotation_euler", 1); v = f.driver.variables.new(); v.name = "v"; v.targets[0].id = cmd; v.targets[0].data_path = '["ROTATION_HELICE"]'; f.driver.expression = "-radians(v)"
bpy.context.view_layer.update(); avant = {o.name: o.matrix_world.copy() for o in bpy.data.objects}
tournants = [o for c in dst.collections for o in c.objects if o.parent is None] + [bpy.data.objects["ARBRE_HELICE"]]
for o in tournants:
    o.parent = axe
bpy.context.view_layer.update()
ec = max(max(abs(a - b) for r, s in zip(o.matrix_world, avant[o.name]) for a, b in zip(r, s)) for o in bpy.data.objects if o.name in avant)
print("ASSEMBLAGE tournants :", sorted(o.name for o in tournants), " ecart de repos %.1e m" % ec, " pilote simple :", f.driver.is_simple_expression)
assert ec < 1e-6 and f.driver.is_simple_expression

SC.frame_start, SC.frame_end = 0, 360; SC.frame_set(int(round(90 - C.BETA_PETIT_PAS)))
PR.camera(SC.camera, (3.05, -3.45, .95), (0, .47, -.02), 42); SC.camera.data.clip_end = 200
n = {c.name: sum(len(p.vertices) - 2 for o in c.all_objects if o.type == "MESH" for p in o.data.polygons) for c in SC.collection.children}
print("ASSEMBLAGE triangles :", n, " total", sum(n.values()), " objets", len(bpy.data.objects))
PR.enregistre(os.path.join(PROJET, "TBM960_ENSEMBLE.blend"))
print("ASSEMBLAGE groupes de noeuds", len(bpy.data.node_groups), " materiaux", [m.name for m in bpy.data.materials])
