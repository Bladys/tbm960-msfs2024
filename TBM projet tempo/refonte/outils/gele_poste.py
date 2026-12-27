# -*- coding: utf-8 -*-
"""Releve les UV actuelles des pieces du poste simple (module cabine : poste, sieges pilotes) dans le fichier maitre d'aujourd'hui, pour que la planche TBM960_CABINE reste valable telle quelle pendant la refonte.
bl gele_poste.py <fus1.blend> <uv_poste_simple.npz>   ; imprime aussi la liste des pieces du module cabine"""
import sys, bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); Z = {"ppi": float(bpy.context.scene["ppi_C"])}
for o in bpy.data.objects:
    if o.type == "MESH" and o.get("atlas") == "C" and len(o.data.polygons):
        o.data.calc_loop_triangles(); u = np.empty(2 * len(o.data.loops), np.float32); o.data.uv_layers["UVMap"].data.foreach_get("uv", u); c = np.empty(3 * len(o.data.vertices), np.float32); o.data.vertices.foreach_get("co", c); Z[o.name] = u; Z["co|" + o.name] = c
        print("PIECE", o.get("module"), o.name, len(o.data.loop_triangles), o["os"], "%.2f" % (sum(p.area for p in o.data.polygons)))
np.savez_compressed(A[1], **Z)
