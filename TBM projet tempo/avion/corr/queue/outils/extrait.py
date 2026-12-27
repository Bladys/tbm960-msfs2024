# extrait de l'ensemble les maillages proches du joint du capot, portes fermees et ouvertes, en reperes H (pouces)
import sys, os
sys.dont_write_bytecode = True
import bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); OUT = A[1]; IN = .0254; C = bpy.data.objects["COMMANDES"]
print("COMMANDES", {k: C[k] for k in C.keys() if not k.startswith("_") and isinstance(C[k], (int, float))})
R = {}
for etat in (0, 100):
    C["PORTE_GAUCHE"] = type(C["PORTE_GAUCHE"])(etat); C["PORTE_DROITE"] = type(C["PORTE_DROITE"])(etat); C.update_tag(); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.objects:
        if o.type != "MESH" or o.hide_render: continue
        e = o.evaluated_get(dg); me = e.data; n = len(me.vertices)
        if not n: continue
        c = np.zeros(3 * n); me.vertices.foreach_get("co", c); M = np.array(e.matrix_world); c = c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN
        if etat == 0 and (c[:, 2].min() > -66 or c[:, 2].max() < -78): continue
        if etat == 100 and not any(k in o.name.upper() for k in ("PORTE", "JOINT", "CADRE", "FEUILLURE")): continue
        if c[:, 2].min() > -40 or c[:, 2].max() < -110: continue
        me.calc_loop_triangles(); t = np.zeros(3 * len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get("vertices", t); mi = np.zeros(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get("material_index", mi)
        k = "%s|%d" % (o.name, etat); R[k + "|v"] = c.astype(np.float32); R[k + "|t"] = t.reshape(-1, 3); print("%-34s %3d  a %.2f..%.2f  x %.2f..%.2f  y %.2f..%.2f  %d tri  %s" % (o.name, etat, c[:, 2].min(), c[:, 2].max(), c[:, 0].min(), c[:, 0].max(), c[:, 1].min(), c[:, 1].max(), len(me.loop_triangles), [m.name for m in me.materials][:3]))
np.savez_compressed(OUT, **R); print("ecrit", OUT, len(R) // 2)
