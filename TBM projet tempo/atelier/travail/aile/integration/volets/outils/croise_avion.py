# -*- coding: utf-8 -*-
"""croisements reels et distances mini entre des pieces de l'aile (debuts de noms) et l'avion (references/avion.blend), a plusieurs etats de volet.
croise_avion.py -- ens.blend avion.blend PREFIXES etats(0,.1,.294,.6,1) [dist=1]"""
import sys, os
W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "/commun", W + "/aile"]
import chemin, famille as FA, file_attente, bpy, numpy as np, mouvement as K
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; IN = .0254
def lit(o):
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); return c, t.reshape(-1, 3)
bpy.ops.wm.open_mainfile(filepath=A[1]); AV = []
for o in bpy.data.objects:
    if o.type != "MESH" or not len(o.data.polygons): continue
    c, t = lit(o)
    if c[:, 0].max() < 20 or c[:, 2].max() < -215 or c[:, 2].min() > -160: continue
    AV.append((o.name, c, t, BVHTree.FromPolygons(c.tolist(), t.tolist()))); print("avion", o.name, len(t), c.min(0).round(1).tolist(), c.max(0).round(1).tolist())
bpy.ops.wm.open_mainfile(filepath=A[0]); P = []
for o in bpy.data.objects:
    if o.type != "MESH" or "os" not in o or not o.name.startswith(tuple(A[2].split(","))) or o.get("cote", "") == "d" or "MOTEUR" in o.name or "FUSELAGE" in o.name: continue
    c, t = lit(o)
    if c[:, 0].min() < 40: P.append((o.name, o["os"], c, t))
for v in [float(x) for x in A[3].split(",")]:
    M = K.etat(volet=v)
    for n, os_, c, t in P:
        m = np.asarray(M.get(os_, np.eye(4))); w = c @ m[:3, :3].T + m[:3, 3]; b = BVHTree.FromPolygons(w.tolist(), t.tolist())
        for na, ca, ta, ba in AV:
            L = b.overlap(ba)
            if L: X = w[t[sorted({a for a, _ in L})]].mean(1); print("volet %.3f CROISE %-26s %-26s %4d couples, boite %s .. %s" % (v, n, na, len(L), X.min(0).round(2).tolist(), X.max(0).round(2).tolist()))
            elif len(A) > 4:
                k = np.nonzero(w[:, 0] < 31.5)[0]; d = [(ba.find_nearest(Vector(w[i])), i) for i in k]; d = [(r[3], i, r[0]) for r, i in d if r[0] is not None and r[3] < 1.5]
                if d: z = min(d, key=lambda q: q[0]); print("volet %.3f distance %-26s %-26s %.3f in en %s" % (v, n, na, z[0], w[z[1]].round(2).tolist()))
