# -*- coding: utf-8 -*-
"""compare.py -- a.blend b.blend : objets de meme nom, ecart des sommets de b a la surface de a et inversement (pouces), nombre de triangles"""
import sys, bpy, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; IN = .0254; R = []
for f in A[:2]:
    bpy.ops.wm.open_mainfile(filepath=f); d = {}
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); d[o.name] = (c, t.reshape(-1, 3))
    R.append(d)
a, b = R; print("seulement dans a :", sorted(set(a) - set(b)), "; seulement dans b :", sorted(set(b) - set(a))); n = 0
for k in sorted(set(a) & set(b)):
    (ca, ta), (cb, tb) = a[k], b[k]
    if len(ca) == len(cb) and len(ta) == len(tb) and np.abs(ca - cb).max() < 1e-4: continue
    Ta, Tb = BVHTree.FromPolygons(ca.tolist(), ta.tolist()), BVHTree.FromPolygons(cb.tolist(), tb.tolist())
    ea = [Ta.find_nearest(p)[3] for p in cb.tolist()]; eb = [Tb.find_nearest(p)[3] for p in ca.tolist()]; i, j = int(np.argmax(ea)), int(np.argmax(eb)); n += 1
    print("%-24s triangles %5d -> %5d ; ecart max %.4f en %s ; %.4f en %s ; sommets a plus de .01 : %d et %d" % (k, len(ta), len(tb), max(ea), np.round(cb[i], 2), max(eb), np.round(ca[j], 2), sum(e > .01 for e in ea), sum(e > .01 for e in eb)))
print(n, "objets changes sur", len(set(a) & set(b)))
