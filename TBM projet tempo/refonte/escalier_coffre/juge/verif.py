# juge : triangles et sommets (comme un export) par module ; paires de pieces qui se coupent selon l'etat des ouvrants
import os, sys, collections
here = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(here))
src = open(os.path.join(R, "outils", "regarde.py"), encoding="utf8").read().split('if "photos" in O:')[0]
g = {"__file__": os.path.join(R, "outils", "regarde.py"), "__name__": "v"}
exec(compile(src, "regarde_tete", "exec"), g)
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SC, pose, base, IN = g["SC"], g["pose_etat"], g["base"], g["IN"]
miens = [o for o in SC.objects if o.type == "MESH" and o.get("module") in ("escalier", "coffre") and not o.hide_render]
mes = {o.name for o in miens}
T = collections.defaultdict(lambda: [0, 0, 0])
for o in miens:
    me = o.data; me.calc_loop_triangles(); uv = me.uv_layers.active
    try: cn = [tuple(round(v, 3) for v in c.vector) for c in me.corner_normals]
    except Exception: cn = [(0, 0, 0)] * len(me.loops)
    S = set()
    for i, l in enumerate(me.loops): S.add((l.vertex_index, cn[i], tuple(round(v, 5) for v in uv.data[i].uv) if uv else 0, l.index and 0))
    t = T[o.get("module")]; t[0] += len(me.loop_triangles); t[1] += len(S); t[2] += 1
for k, v in T.items(): print("COMPTE %s triangles %d sommets %d pieces %d par_tri %.2f" % (k, v[0], v[1], v[2], v[1] / v[0]))
vis = [o for o in SC.objects if o.type == "MESH" and not o.hide_render and o.data.polygons]
def arbre(o):
    mw = o.matrix_world; V = [mw @ v.co for v in o.data.vertices]
    lo = Vector([min(p[i] for p in V) for i in range(3)]); hi = Vector([max(p[i] for p in V) for i in range(3)])
    return BVHTree.FromPolygons(V, [list(p.vertices) for p in o.data.polygons]), lo, hi, mw.copy()
ignore = ("COUTURES", "BANDES", "ETIQUETTES", "TOLE")
vis = [o for o in vis if not any(m and any(k in m.name for k in ignore) for m in o.data.materials)]
for cmd in ("cabine", "pilote", "soute", "gpu"):
    pose({cmd: 0}); bpy.context.view_layer.update(); M0 = {o.name: o.matrix_world.copy() for o in vis}
    pose({cmd: .5}); bpy.context.view_layer.update(); M5 = {o.name: o.matrix_world.copy() for o in vis}
    pose({cmd: 1}); bpy.context.view_layer.update(); M1 = {o.name: o.matrix_world.copy() for o in vis}
    diff = lambda a, b: max(abs(a[i][j] - b[i][j]) for i in range(4) for j in range(4)) > 1e-5
    mob = {n for n in M0 if diff(M0[n], M5[n]) or diff(M0[n], M1[n])}
    if not mob & mes: continue
    res = collections.defaultdict(dict)
    for s in (0, .1, .25, .5, .75, .9, 1):
        pose({cmd: s}); bpy.context.view_layer.update()
        A = {o.name: arbre(o) for o in vis}
        for a in vis:
            if a.name not in mob: continue
            ta, lo, hi, mwa = A[a.name]
            for b in vis:
                if b.name == a.name or (a.name not in mes and b.name not in mes): continue
                tb, lo2, hi2, mwb = A[b.name]
                if any(lo[i] > hi2[i] or lo2[i] > hi[i] for i in range(3)): continue
                if b.name in mob and not (diff(M0[a.name].inverted() @ M0[b.name], M1[a.name].inverted() @ M1[b.name]) or diff(M0[a.name].inverted() @ M0[b.name], M5[a.name].inverted() @ M5[b.name])): continue
                n = len(ta.overlap(tb))
                if n: res[tuple(sorted((a.name, b.name)))][s] = n
    pose({cmd: 0})
    L = sorted(res.items(), key=lambda kv: -max(kv[1].values()))
    print("CROISE %s : %d paires" % (cmd, len(L)))
    for k, v in L[:45]: print("CROISE %s %-28s %-28s %s" % (cmd, k[0], k[1], " ".join("%s:%d" % (s, v.get(s, 0)) for s in (0, .1, .25, .5, .75, .9, 1))))
