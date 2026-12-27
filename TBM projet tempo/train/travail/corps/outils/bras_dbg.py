# -*- coding: utf-8 -*-
"""Faces du flanc droit du bras : ecart entre la normale de chaque coin et celle du plan, et cote X des sommets."""
import bpy, sys, numpy as np
f = sys.argv[sys.argv.index("--") + 1]; bpy.ops.wm.open_mainfile(filepath=f); o = bpy.data.objects["CORPS_BRAS_GALET"]; me = o.data
V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3) / .0254; X = V[:, 0]
N = np.empty(len(me.loops) * 3); me.corner_normals.foreach_get("vector", N); N = N.reshape(-1, 3); k = 0
for p in me.polygons:
    n = np.array(p.normal)
    if n[0] < -.95 and p.area / .0254 ** 2 > .02:
        d = [float(N[i] @ n) for i in p.loop_indices]
        if min(d) < .995 or n[0] > -.9995:
            k += 1; print("DBG aire %.3f nx %.4f X %s coins %s sharp %s" % (p.area / .0254 ** 2, n[0], ["%.3f" % X[v] for v in p.vertices], ["%.3f" % q for q in d], [me.edges[me.loops[i].edge_index].use_edge_sharp for i in p.loop_indices]))
print("DBG", k)
