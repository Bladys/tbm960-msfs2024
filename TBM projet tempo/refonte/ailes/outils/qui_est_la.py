# -*- coding: utf-8 -*-
"""Quelles pieces et quelles finitions sont pres d'un point ou dans une boite ? qui_est_la.py -- <blend> x0,x1,y0,y1,a0,a1[;boite2...]   (pouces, repere H, aile gauche)"""
import bpy, sys
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
B = [[float(v) for v in b.split(",")] for b in A[1].split(";")]; bpy.context.view_layer.update()
for b in B:
    print("BOITE", b)
    for o in bpy.data.objects:
        if o.type != "MESH" or o.name.endswith(".D") or not len(o.data.polygons): continue
        me = o.data; c = np.zeros(3 * len(me.polygons)); me.polygons.foreach_get("center", c); M = np.array(o.matrix_world); c = c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; h = np.c_[c[:, 0], c[:, 2], -c[:, 1]] / .0254
        g = (h[:, 0] > b[0]) & (h[:, 0] < b[1]) & (h[:, 1] > b[2]) & (h[:, 1] < b[3]) & (h[:, 2] > b[4]) & (h[:, 2] < b[5])
        if not g.any(): continue
        mi = np.zeros(len(me.polygons), int); me.polygons.foreach_get("material_index", mi); n = {}
        for i in np.nonzero(g)[0]: k = me.materials[mi[i]].name if len(me.materials) else "-"; n[k] = n.get(k, 0) + 1
        print("  %-28s os %-14s pl %s cote %-2s %s" % (o.name, o.get("os", ""), o.get("atlas", ""), o.get("cote", ""), n))
