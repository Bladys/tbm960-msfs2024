# -*- coding: utf-8 -*-
"""lit_porte_fermee.py (Blender) : porte de la refonte (essai de 9 h 58), pieces PP_* fermees -> porte_fermee.npz, repere H en pouces"""
import bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath="H:/TBM 980/TBM 960/TBM projet tempo/refonte/essais/porte_pilote/projet/TBM960_FUSELAGE.blend"); bpy.context.view_layer.update(); D = {}
for o in bpy.data.objects:
    if o.type == "MESH" and (o.name.startswith("PP_") or o.name.startswith("VITRE_PILOTE")):
        m = o.data; m.calc_loop_triangles(); v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get("co", v); v = np.c_[v.reshape(-1, 3), np.ones(len(m.vertices))] @ np.array(o.matrix_world).T; v = v[:, :3] / .0254; t = np.empty(len(m.loop_triangles) * 3, int); m.loop_triangles.foreach_get("vertices", t); D[o.name + "|v"] = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1); D[o.name + "|t"] = t.reshape(-1, 3)
np.savez("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail/porte_fermee.npz", **D); print("ecrit", len(D) // 2)
