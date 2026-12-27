# -*- coding: utf-8 -*-
"""Mesure de la prise de l'avion dans le repere de la fiche enfoncee, et contacts."""
import sys, os; sys.dont_write_bytecode = True; W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun", W + "gpu"]
import chemin, file_attente, bpy, numpy as np, pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import mouv_gpu_cable as C
A = sys.argv[sys.argv.index("--") + 1:]; IN = .0254; bpy.ops.wm.open_mainfile(filepath=A[0])
def geom(o):
    me = o.data; c = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; me.calc_loop_triangles(); t = np.zeros(3 * len(me.loop_triangles), int); me.loop_triangles.foreach_get("vertices", t); return np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN, t.reshape(-1, 3)
R0 = np.linalg.inv(C.FICHE_SOL); M1 = np.linalg.inv(C.fiche(1.0)); loc = lambda M, c: c @ M[:3, :3].T + M[:3, 3]
MOI = {o.name: (loc(R0, geom(o)[0]), geom(o)[1]) for o in bpy.data.objects if o.type == "MESH" and o.get("os") == "FICHE" and not o.name.startswith("ETIQUETTE")}
with bpy.data.libraries.load(A[1], link=False) as (s, d): d.objects = [n for n in s.objects if "GPU_PRISE" in n]
for o in d.objects: bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update(); o = d.objects[0]; c, t = geom(o); c = loc(M1, c); print(o.name, len(c), len(t)); pickle.dump((c, t), open(W + "travail/gpu/cable/prise_locale.pkl", "wb"))
# coupes de la prise a differentes profondeurs (repere fiche : z = 0 face avant, negatif = vers le fond de la prise)
def coupe(c, t, z):
    S = []
    for tr in t:
        P = c[tr]; s = P[:, 2] - z
        q = [P[i] + (P[j] - P[i]) * s[i] / (s[i] - s[j]) for i, j in ((0, 1), (1, 2), (2, 0)) if s[i] * s[j] < 0]
        if len(q) == 2: S += [q[0][:2], q[1][:2]]
    return np.array(S)
for z in (-.05, .1, .3, .6, .9, 1.2, 1.5, 1.7):
    S = coupe(c, t, z)
    if len(S) == 0: print("z %.2f vide" % z); continue
    # amas : broches (petits) et blindage
    r = []
    for x0 in (-1, 0, 1):
        m = np.hypot(S[:, 0] - x0, S[:, 1]) < .34
        if m.any(): q = S[m]; r.append("broche x=%+d : x %.3f..%.3f y %.3f..%.3f" % (x0, q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max()))
    m = np.min([np.hypot(S[:, 0] - x0, S[:, 1]) for x0 in (-1, 0, 1)], 0) >= .34; q = S[m]; a, b = q[np.abs(q[:, 1]) < .3], q[np.abs(q[:, 0]) < .6]
    print("z %.2f |" % z, " ; ".join(r), "| interieur x", (round(a[a[:, 0] < 0, 0].max(), 3), round(a[a[:, 0] > 0, 0].min(), 3)) if len(a) and (a[:, 0] < 0).any() and (a[:, 0] > 0).any() else None, "y", (round(b[b[:, 1] < 0, 1].max(), 3), round(b[b[:, 1] > 0, 1].min(), 3)) if len(b) and (b[:, 1] < 0).any() and (b[:, 1] > 0).any() else None)
B = BVHTree.FromPolygons(c.tolist(), t.tolist())
for n, (p, f) in MOI.items():
    b = BVHTree.FromPolygons(p.tolist(), f.tolist()); r = b.overlap(B)
    if r: g = np.array([p[f[i]].mean(0) for i, _ in r]); h = np.array([c[t[j]].mean(0) for _, j in r]); print(n, len(r), "moi", np.round(g.min(0), 2), np.round(g.max(0), 2), "| prise", np.round(h.min(0), 2), np.round(h.max(0), 2)); print("     ", sorted({tuple(np.round(q, 1)) for q in h})[:14])
