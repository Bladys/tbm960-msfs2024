# -*- coding: utf-8 -*-
"""coins_changes.py <dossier de travail> <PIECE1,PIECE2> : quels coins changent de normale quand on reunit les pieces (controle de cuire_moteur.py), piece par piece."""
import sys, os
SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "avion", "src"); sys.path.insert(0, SRC)
A = sys.argv[sys.argv.index("--") + 1:]; D0, NOMS_ = A[0], tuple(A[1].split(","))
f = os.path.join(SRC, "cuire_moteur.py"); t = open(f, encoding="utf-8").read(); t = t[:t.index("def cuit(")]
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [D0, "K"]; G = {"__file__": f, "__name__": "c"}; exec(compile(t, f, "exec"), G)
import numpy as np, bpy
from collections import Counter
def lis(m):
    n = np.empty(len(m.loops) * 3, np.float32); m.corner_normals.foreach_get("vector", n); return n.reshape(-1, 3)
for o in [o for o in G["PIECES"] if o.name.startswith(NOMS_)]:
    c = o.copy(); c.data = o.data.copy(); G["SC"].collection.objects.link(c); c.parent = None; c.matrix_world = G["Matrix"].Identity(4); a = lis(c.data)
    for x in bpy.data.objects: x.select_set(False)
    v = bpy.data.objects.new("V", bpy.data.meshes.new("V")); G["SC"].collection.objects.link(v); c.select_set(True); v.select_set(True); bpy.context.view_layer.objects.active = v; bpy.context.view_layer.update(); bpy.ops.object.join(); m = v.data; b = lis(m); ec = np.abs(a - b).max(1); q = np.flatnonzero(ec > .03)
    pol = np.repeat(np.arange(len(m.polygons)), [p.loop_total for p in m.polygons]); print("COINS %-16s %5d coins, %4d changes, pire %.2f" % (o.name, len(a), len(q), ec.max()), flush=True); vu = Counter()
    for i in q:
        p = m.polygons[pol[i]]; w = m.vertices[m.loops[i].vertex_index].co / .0254; cos = float(np.dot(a[i], np.array(p.normal))); mat = m.materials[p.material_index].name; vu[mat] += 1
        if vu[mat] < 7: print("   %-14s x %.3f y %.3f s %.3f  aire %.6f po2 cotes %d  avant.face %.2f apres.face %.2f ecart %.2f long max %.3f" % (mat, w.x, -99 if 0 else w.y, -w.z - 3.85, p.area / .0254 ** 2, p.loop_total, cos, float(np.dot(b[i], np.array(p.normal))), ec[i], max((m.vertices[p.vertices[k]].co - m.vertices[p.vertices[k - 1]].co).length for k in range(p.loop_total)) / .0254), flush=True)
    print("  ", dict(vu)); bpy.data.objects.remove(v)
