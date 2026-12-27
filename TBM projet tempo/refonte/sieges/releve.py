# -*- coding: utf-8 -*-
"""Releve les maillages d'un fichier construit dans un .npz lisible hors de Blender (repere H, pouces) : pour les mesures et la preuve de matiere.
bl refonte/sieges/releve.py <fus1.blend> <sortie.npz> [debut de nom, debut de nom]"""
import sys, json
import bpy
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); deb = tuple(A[2].split(",")) if len(A) > 2 else ("",); Z, I = {}, []
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith(deb) or not len(o.data.polygons): continue
    me = o.data; me.calc_loop_triangles(); n = len(me.vertices); V = np.empty(3 * n, np.float32); me.vertices.foreach_get("co", V); V = (V.reshape(-1, 3) @ np.array(o.matrix_world, np.float32)[:3, :3].T + np.array(o.matrix_world, np.float32)[:3, 3]) / .0254; V = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1)
    t = np.empty(3 * len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get("loops", t); t = t.reshape(-1, 3); w = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", w); N = np.empty(3 * len(me.loops), np.float32); me.corner_normals.foreach_get("vector", N); N = N.reshape(-1, 3); N = np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1); U = np.empty(2 * len(me.loops), np.float32); me.uv_layers["UVMap"].data.foreach_get("uv", U); pi = np.empty(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get("polygon_index", pi); mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi)
    k = "o%d" % len(I); Z[k + "V"], Z[k + "T"], Z[k + "L"], Z[k + "N"], Z[k + "U"], Z[k + "M"] = V, w[t], t, N, U.reshape(-1, 2), mi[pi]; I.append(dict(nom=o.name, atlas=str(o.get("atlas", "")), os=str(o.get("os", "")), jumeau=str(o.get("jumeau", "")), detail=str(o.get("detail", "")), mats=[m.name if m else "" for m in me.materials]))
np.savez_compressed(A[1], index=json.dumps(I), ppi=json.dumps({k: float(v) for k, v in bpy.context.scene.items() if k.startswith("ppi_")}), **Z); print("releve", len(I), "objets", A[1])
