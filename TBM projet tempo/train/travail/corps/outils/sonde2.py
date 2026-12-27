# -*- coding: utf-8 -*-
"""Rayon exterieur du bas de jupe, mesure sur le maillage construit (repere T)."""
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import bpy, numpy as np, cotes_train as K
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); o = bpy.data.objects["CORPS_FUT"]; me = o.data; n = len(me.vertices); V = np.empty(n * 3); me.vertices.foreach_get("co", V); B = np.array(o.matrix_world); V = V.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; V = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1) / .0254
I = np.linalg.inv(K.T2H); V = V @ I[:3, :3].T + I[:3, 3]; me.calc_loop_triangles(); T = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", T); arbre = BVHTree.FromPolygons(V.tolist(), T.reshape(-1, 3).tolist())
az = (0, 6, 12, 18, 24, 28, 32, 34, 36, 40, 60, 80, 90, 100, 110, 120, 140, 160, 180); az = az + tuple(-a for a in az[1:-1])
print("SONDE", " " * 6, " ".join("%5d" % a for a in az))
for y in (14.64, 14.7, 14.8, 14.9, 15.0, 15.1, 15.25, 15.4, 15.6, 15.8, 16.0):
    L = []
    for a in az:
        d = Vector((np.sin(np.radians(a)), 0, np.cos(np.radians(a)))); h = arbre.ray_cast(Vector((0, y, 0)) + d * 6, -d); L.append(6 - h[3] if h[0] is not None else np.nan)
    print("SONDE %6.2f " % y, " ".join("%5.2f" % r for r in L))
b = V[(V[:, 1] < 15.0)]; print("SONDE plus bas sommet", b[:, 1].min().round(3))
for x, z in ((0, 2.2), (0, 2.28), (1.9, 2.2), (-1.9, 2.2), (2.1, 1.6), (-2.1, 1.6), (2.45, .2), (-2.36, .2), (2.3, -.9), (1.0, -2.05), (0, -2.3), (1.4, 1.9), (-1.4, 1.9)):
    h = arbre.ray_cast(Vector((x, 13, z)), Vector((0, 1, 0))); print("SONDE dessous a (%.2f, %.2f) : Y %s" % (x, z, None if h[0] is None else round(h[0].y, 3)))
