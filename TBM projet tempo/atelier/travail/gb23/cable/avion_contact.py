# -*- coding: utf-8 -*-
"""Croisements triangle contre triangle et distances entre la fiche, le cable et l'avion (refs/avion.blend), a plusieurs moments. blender --background --python avion_contact.py -- cable.blend"""
import sys, os
sys.dont_write_bytecode = True; W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun"]
import chemin, file_attente
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import mouvement as K, mouv_gb23_cable as C
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
def pts(o): c = np.zeros(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3); M = np.array(o.matrix_world); c = c @ M[:3, :3].T + M[:3, 3]; return c[:, [0, 2, 1]] * [1, 1, -1] / .0254
MOI = [(o.name, o["os"], pts(o), [tuple(p.vertices) for p in o.data.polygons]) for o in bpy.data.objects if o.type == "MESH" and o.get("os") in ("FICHE", "CABLE") and not o.name.startswith("ETIQUETTE")]
with bpy.data.libraries.load(W + "gb23/refs/avion.blend", link=False) as (s, d): d.objects = list(s.objects)
for o in d.objects: bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update(); AV = [(o.name, pts(o), [tuple(p.vertices) for p in o.data.polygons]) for o in d.objects if o.type == "MESH" and len(o.data.polygons)]; AV = [(n, P, F, BVHTree.FromPolygons(P.tolist(), F)) for n, P, F in AV]; BF = {n: F for n, _, F, _ in AV}; print(len(AV), "pieces de l'avion")
for v in (.60, .66, .72, .76, .80, .82, .85, .90, .95, 1.0):
    M = K.etat(cable=v); L = []; prox = []
    for n, g, P, F in MOI:
        Q = K.deforme(g, v, P) if g in K.CHAINES else P @ np.asarray(M[g])[:3, :3].T + np.asarray(M[g])[:3, 3]; b = BVHTree.FromPolygons(Q.tolist(), F); lo, hi = Q.min(0) - 3, Q.max(0) + 3
        for m, R, _, c in AV:
            if (R.max(0) < lo).any() or (R.min(0) > hi).any(): continue
            k = b.overlap(c)
            if k: i = np.array([Q[list(F[p])].mean(0) for p, _ in k]); L.append((n, m, len(k), np.round(i.mean(0), 1).tolist()))
            if k and v in (.85, 1.0): I = np.linalg.inv(C.fiche(v)); z = [(P_ @ I[:3, :3].T + I[:3, 3]) for P_ in (Q, R)]; print("   ", v, n, m, "repere fiche :", sorted({tuple(np.round(z[1][list(BF[m][q])].mean(0), 2).tolist()) for _, q in k})[:12], "faces fiche z", sorted({tuple(np.round(z[0][list(F[p])].mean(0), 2).tolist()) for p, _ in k})[:12])
            w = [(c.find_nearest(Vector(q))[3] or 9, i) for i, q in enumerate(Q[::3])]; j = min(w)
            if j[0] < 1.0: prox.append((round(j[0], 3), n, m))
    print("cable %.2f croisements" % v, L or "aucun", "| proches (in)", sorted(prox)[:6])
