"""Croisements entre les pieces du moteur (groupe MOTEUR) et toutes les autres. -- <blend> [seul=A,B] : liste nom, nom, nombre de paires de faces, centre (x, y, e) et etendue."""
import sys; sys.dont_write_bytecode = True
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; O = dict(x.split("=", 1) for x in A if "=" in x); bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; T = {}; seul = [x for x in O.get("seul", "").split(",") if x]
for o in bpy.data.objects:
    if o.type != "MESH": continue
    me = o.data; v = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); M = np.array(o.matrix_world); v = v @ M[:3, :3].T + M[:3, 3]; P = np.stack([v[:, 0], v[:, 2], v[:, 1]], 1) / IN; P[:, 2] -= 3.66
    f = [tuple(p.vertices) for p in me.polygons]; T[o.name] = (BVHTree.FromPolygons(P.tolist(), f), P.min(0), P.max(0), np.array([P[list(q)].mean(0) for q in f]), o.get("groupe"))
N = sorted(T); vu = set()
for a in N:
    if T[a][4] != "MOTEUR" or (seul and not any(a.startswith(s) for s in seul)): continue
    for b in N:
        if a == b or (b, a) in vu or (T[a][1] > T[b][2]).any() or (T[b][1] > T[a][2]).any(): continue
        vu.add((a, b)); r = T[a][0].overlap(T[b][0])
        if r:
            c = T[a][3][[i for i, _ in r]]; print("CROISE|%s|%s|%d|%s|%s" % (a, b, len(r), np.round(c.mean(0), 1), np.round(np.ptp(c, axis=0), 1)))
