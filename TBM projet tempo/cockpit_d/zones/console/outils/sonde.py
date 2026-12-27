# -*- coding: utf-8 -*-
"""sonde.py : ce que voit la camera « selecteur » le long de quelques lignes de l'image (objet, face, coordonnees de texture), et la maille livree de CONSOLE_CAISSE, pour l'etude hors de Blender"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy
from construit import Z, RE, VAL
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=Z + "/sortie/console_bas.blend"); S = bpy.context.scene; RE.prepare("studio", ech=1); S.render.resolution_percentage = 5; RE.vise(VAL["O_FACE"], Z + "/brouillon/sonde.png", d=300, cap=-8, site=14, champ=34); S.render.resolution_percentage = 100
c = S.camera; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); fr = [c.matrix_world @ v for v in c.data.view_frame(scene=S)]; tr, br, bl, tl = fr; o = c.matrix_world.translation; out = []
for y in (100, 250, 300, 340, 500):
    for x in range(60, 300, 4):
        p = tl + (tr - tl) * ((x + .5) / 1280) + (bl - tl) * ((y + .5) / 720); ok, loc, n, f, ob, _ = S.ray_cast(dg, o, (p - o).normalized())
        if ok: me = ob.data; pl = me.polygons[f]; out.append((y, x, ob.name, f, me.materials[pl.material_index].name, [round(v * 1000, 2) for v in loc]))
import json; json.dump(out, open(Z + "/brouillon/sonde.json", "w"))
m = bpy.data.objects["CONSOLE_CAISSE"]; me = m.data; W = np.array(m.matrix_world); np.savez(Z + "/brouillon/caisse_bas.npz", v=np.array([v.co[:] for v in me.vertices]) * 1000, n=np.array([len(p.vertices) for p in me.polygons]), f=np.array([l.vertex_index for l in me.loops]), u=np.array([d.uv[:] for d in me.uv_layers[0].data]), W=W, c=np.array([x.vector[:] for x in me.corner_normals])); print("sonde faite", [l.name for l in me.uv_layers])
