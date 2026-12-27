# -*- coding: utf-8 -*-
"""Couche la fiche a plat (repere de la fiche = repere du chariot, a 1 in du sol) avec un bout de cable, pour la comparer a fourni_03 sous le meme angle. fiche_couchee.py -- cable.blend sortie.blend"""
import sys
sys.dont_write_bytecode = True; W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun"]
import chemin, file_attente
import bpy, numpy as np
from mathutils import Matrix
import mouvement as K, mouv_gb23_cable as C
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); I = np.linalg.inv(C.FICHE_REPOS); I[:3, 3] += [0, 1.0, 0]
for o in list(bpy.data.objects):
    if o.type != "MESH" or "os" not in o: continue
    if o["os"] not in ("FICHE", "CABLE"): bpy.data.objects.remove(o); continue
    n = len(o.data.vertices); c = np.zeros(3 * n); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3); M = np.array(o.matrix_world); c = c @ M[:3, :3].T + M[:3, 3]; P = c[:, [0, 2, 1]] * [1, 1, -1] / .0254
    if o["os"] == "CABLE": P = K.deforme("CABLE", 0.0, P)
    P = P @ I[:3, :3].T + I[:3, 3]; Q = P[:, [0, 2, 1]] * [1, -1, 1] * .0254; o.parent = None; o.matrix_world = Matrix.Identity(4); o.data.vertices.foreach_set("co", Q.ravel()); o.data.update(); o["os"] = "CHARIOT"
m = bpy.data.meshes.new("sol"); m.from_pydata([(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [], [(0, 1, 2, 3)]); s = bpy.data.objects.new("SOL_VUE", m); bpy.context.scene.collection.objects.link(s); t = bpy.data.materials.new("sol"); t.use_nodes = True; b = next(n for n in t.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (.62, .66, .72, 1); b.inputs["Roughness"].default_value = .55; m.materials.append(t)
bpy.ops.wm.save_as_mainfile(filepath=A[1]); print("range", A[1])
