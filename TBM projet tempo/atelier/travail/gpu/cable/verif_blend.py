# -*- coding: utf-8 -*-
"""Verification de la fiche et du cable souple contre l'avion, contre le sol, et des tirets contre leur brin, dans plusieurs etats.
bl verif_blend.py <cable.blend> <avion.blend>"""
import sys, os; sys.dont_write_bytecode = True; W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun", W + "gpu"]
import chemin, file_attente, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import mouvement as K, cotes_gpu as G, mouv_gpu_cable as C
A = sys.argv[sys.argv.index("--") + 1:]; IN = .0254; bpy.ops.wm.open_mainfile(filepath=A[0])
def geom(o):
    me = o.data; c = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; me.calc_loop_triangles(); t = np.zeros(3 * len(me.loop_triangles), int); me.loop_triangles.foreach_get("vertices", t); return np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN, t.reshape(-1, 3)
MOI = {o.name: (o["os"],) + geom(o) for o in bpy.data.objects if o.type == "MESH" and o.get("os") in ("FICHE", "CABLE") and not o.name.startswith("ETIQUETTE")}
with bpy.data.libraries.load(A[1], link=False) as (s, d): d.objects = list(s.objects)
AV = {}
for o in d.objects:
    if o and o.type == "MESH" and "GPU_CABLE_PARC" not in o.name:
        bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
for o in d.objects:
    if o and o.type == "MESH" and "GPU_CABLE_PARC" not in o.name:
        c, t = geom(o)
        if len(t) and np.all(c.max(0) > [-150, -5, -100]) and np.all(c.min(0) < [-55, 50, -10]): AV[o.name] = (BVHTree.FromPolygons(c.tolist(), t.tolist()), c.min(0), c.max(0))
print("pieces de l'avion autour :", len(AV))
for v in (.001, .1, .2, .3, .4, .5, .55, .6, .7, .8, .85, .9, .95, 1.0):
    M = K.etat(cable=v)["FICHE"]; pire = []; cont = {}; bas = 9; tub = None; P = {}
    for n, (os_, c, t) in MOI.items(): P[n] = (c @ M[:3, :3].T + M[:3, 3] if os_ == "FICHE" else K.deforme("CABLE", v, c), t)
    for n, (c, t) in P.items():
        bas = min(bas, c[:, 1].min()); b = BVHTree.FromPolygons(c.tolist(), t.tolist())
        for a, (arb, lo, hi) in AV.items():
            if np.any(c.max(0) < lo - 3) or np.any(c.min(0) > hi + 3): continue
            r = b.overlap(arb)
            if r: cont[(n, a)] = len(r); continue
            m = [arb.find_nearest(Vector(q))[3] or 9 for q in c[:: max(1, len(c) // 700)]]; pire.append((round(min(m), 3), n, a))
    # tirets : hauteur au-dessus du brin (sommets et milieux)
    ct, tt = P["CABLE_SOUPLE_TIRETS"]; tu = BVHTree.FromPolygons(P["CABLE_SOUPLE"][0].tolist(), P["CABLE_SOUPLE"][1].tolist()); q = ct.reshape(-1, 4, 3) if len(ct) % 4 == 0 else None; h = []
    e = np.vstack([q[:, 0], q[:, 1], q[:, 2], q[:, 3], q.mean(1), (q[:, 0] + q[:, 1]) / 2, (q[:, 2] + q[:, 3]) / 2, (q[:, 0] + q[:, 3]) / 2, (q[:, 1] + q[:, 2]) / 2])
    for x in e: r = tu.find_nearest(Vector(x)); h.append((Vector(x) - r[0]).dot(r[1]))
    H = G.applique(G.VERS_AVION, np.vstack([c for c, _ in P.values()])); k = H[np.abs(H[:, 0]) < 50, 2]
    print("v %.3f  dessous %.3f in | tirets %.3f a %.3f | helice a max %s | plus proche %s | contacts %s" % (v, bas, min(h), max(h), "%.1f" % k.max() if len(k) else "-", sorted(pire)[:2], cont))
