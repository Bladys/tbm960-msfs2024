# -*- coding: utf-8 -*-
"""Lecture seule : 1) dos vus sous le volet sorti (vues de perce.py), 2) export de l'auteur vu comme en jeu, 3) quelle piece fait la languette noire du bout de volet."""
import sys, os
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(os.path.dirname(ICI))); os.environ["FAMILLE"] = "aile"; sys.path.insert(0, R + "/atelier/commun")
src = open(ICI + "/dos.py", encoding="utf8").read(); exec(compile(src[:src.index("VUES = [")], "dos_entete", "exec"), globals())
import bpy, numpy as np, mouvement as K
from mathutils import Matrix, Vector
def pose(etat):
    T = K.etat(**etat)
    for o in P:
        if o["os"] in K.CHAINES: continue
        m = T[o["os"]]; B = np.eye(4); B[:3, :3] = VBn @ m[:3, :3] @ VBn.T; B[:3, 3] = VBn @ m[:3, 3] * IN; o.matrix_world = Matrix(B.tolist()) @ REPOS[o.name]
bpy.ops.wm.open_mainfile(filepath=R + "/essais/juge_ailes/projet/TBM960_AILES.blend")
P = [o for o in bpy.context.scene.objects if o.type == "MESH" and "os" in o]; REPOS = {o.name: o.matrix_world.copy() for o in P}; VBn = np.array(VB)
pose(dict(volet=1.0)); bpy.context.view_layer.update()
# quelle piece : rayons de la camera RAIL_E de voir.py (1200 x 960, focale 85) vers la languette noire
W, H, foc = 1200, 960, 85.0; c = VB @ Vector((199, -7, -172)) * IN; z = (VB @ Vector((-.8, -.5, -1))).normalized(); x = Vector((0, 0, 1)).cross(z).normalized(); y = z.cross(x); C = c + z * 24 * IN * foc / 36
dg = bpy.context.evaluated_depsgraph_get()
for o in P:
    if o.get("cote", "") == "d": o.hide_viewport = True
dg = bpy.context.evaluated_depsgraph_get()
for px, py in ((322, 232), (328, 250), (333, 268), (320, 222), (200, 262), (175, 250)):
    d = (-z + x * ((px - W / 2) / W * 36 / foc) + y * (-(py - H / 2) / W * 36 / foc)).normalized()
    ok, loc, n, i, ob, M_ = bpy.context.scene.ray_cast(dg, C, d)
    q = loc / IN if ok else Vector((0, 0, 0))
    print("RAYON", (px, py), ob.name if ok else None, ob.get("module") if ok else "", "en", [round(q.x, 1), round(q.z, 1), round(-q.y, 1)], flush=True)
for o in P: o.hide_viewport = False
SC, M, cam = decor()
for o in P:
    if o.get("cote", "") == "d": o.hide_render = True
    elif any(mm and ("GLACE" in mm.name or "ETIQUETTE" in mm.name or "TOLE" in mm.name) for mm in o.data.materials): o.hide_render = True
    o.data.materials.clear(); o.data.materials.append(M)
vue(SC, cam, "p1_VOLET", (114, -16, -188), (.35, -.35, -1), 185)
vue(SC, cam, "p1_PHOTO_BAS", (120, -12, -165), (.5, -.45, -1), 210)
vue(SC, cam, "p1_coin_103", (103.4, -12.5, -180), (.5, -.45, -1), 22)
vue(SC, cam, "p1_coin_146", (146.5, -7.6, -176.8), (.35, -.35, -1), 22)
F = R + "/essais/ailes/projet/TBM960_AILES_EXPORT.blend"
bpy.ops.wm.open_mainfile(filepath=F); SC, M, cam = decor()
col = bpy.data.collections.get("TBM960_AILE_GAUCHE_LOD0"); G = {o.name for o in col.all_objects}
for o in SC.objects:
    if o.type == "MESH":
        o.hide_render = o.name not in G or any(mm and ("GLACE" in mm.name or "ETIQUETTE" in mm.name or "TOLE" in mm.name or "VITRE" in mm.name) for mm in o.data.materials) or "VITRES" in o.name
        o.data.materials.clear(); o.data.materials.append(M)
dg = bpy.context.evaluated_depsgraph_get(); pts = [ob.matrix_world @ Vector(v) for ob in SC.objects if ob.type == "MESH" and ob.name in G for v in ob.bound_box]
lo = [min(p[i] for p in pts) / IN for i in range(3)]; hi = [max(p[i] for p in pts) / IN for i in range(3)]; print("EXPORT boite pouces (blender)", [round(v) for v in lo], [round(v) for v in hi], flush=True)
for n, c, d, l in (("x_arr", (130, -10, -180), (0, .1, -1), 210), ("x_dessous", (138, -10, -160), (0, -1, .001), 236), ("x_dessus", (138, -3, -160), (0, 1, .001), 236), ("x_bout", (238, 4, -150), (.8, .25, -.6), 50), ("x_bout_dessous", (240, 4, -150), (.1, -1, -.1), 45), ("x_longeron", (150, -10, -172), (.1, -.35, -1), 110)):
    vue(SC, cam, n, c, d, l)
