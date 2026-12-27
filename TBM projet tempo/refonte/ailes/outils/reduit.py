# -*- coding: utf-8 -*-
"""combien de triangles on peut retirer d'une piece sans la deformer de plus de E mm : essai par fusion d'aretes (Decimate), ecart mesure dans les deux sens.
bl reduit.py <fichier.blend> <sortie.json> lettres=X [mini=150] [tol=.1,.15,.2,.3] [noms=MVOLET_,…]"""
import sys, json, time, math
import bpy, bmesh
import numpy as np
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; O = dict(a.split("=", 1) for a in A if "=" in a); P = [a for a in A if "=" not in a]; TOL = [float(x) for x in O.get("tol", ".1,.15,.2,.3").split(",")]
bpy.ops.wm.open_mainfile(filepath=P[0]); L = [o for o in bpy.data.objects if o.type == "MESH" and o.get("atlas") in O.get("lettres", "X") and o.get("cote", "") in ("", "g")]
if "noms" in O: L = [o for o in L if o.name.startswith(tuple(O["noms"].split(",")))]


def mesure(me0, me1):
    """plus grand ecart (mm) entre deux maillages, sommets, milieux d'aretes et centres de l'un sur l'autre"""
    r = 0.0
    for a, b in ((me0, me1), (me1, me0)):
        t = BVHTree.FromPolygons([tuple(v.co) for v in b.vertices], [tuple(p.vertices) for p in b.polygons]); co = np.array([v.co for v in a.vertices])
        Q = [co] + [co[np.array([e.vertices[:] for e in a.edges])].mean(1), np.array([p.center for p in a.polygons])]
        for q in np.concatenate(Q): h = t.find_nearest(q); r = max(r, h[3] if h[0] is not None else 1)
    return r * 1000


R = []; t0 = time.time(); SC = bpy.context.scene
for o in sorted(L, key=lambda o: -len(o.data.polygons)):
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles)
    if n < int(O.get("mini", 150)): continue
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.triangulate(bm, faces=bm.faces); b = bpy.data.meshes.new("b"); bm.to_mesh(b); bm.free(); q = bpy.data.objects.new("q", b); SC.collection.objects.link(q); m = q.modifiers.new("d", "DECIMATE"); m.decimate_type = "COLLAPSE"; m.use_collapse_triangulate = True; res = {}; pts = []
    for ra in (.95, .9, .85, .8, .75, .7, .65, .6, .55, .5, .45, .4, .35, .3):
        m.ratio = ra; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); e = q.evaluated_get(dg); w = bpy.data.meshes.new_from_object(e); d = mesure(b, w); pts.append((len(w.polygons), d)); bpy.data.meshes.remove(w)
        if d > max(TOL) * 1.6: break
    for t in TOL: z = [k for k, d in pts if d <= t]; res[t] = min(z) if z else n
    R.append(dict(nom=o.name, tri=n, res=res, pts=pts)); bpy.data.objects.remove(q); print("%-30s %5d  %s" % (o.name, n, "  ".join("%.2f:%5d" % (t, res[t]) for t in TOL)), flush=True)
json.dump(R, open(P[1], "w")); print("TOTAL %d  %s   %.0f s" % (sum(r["tri"] for r in R), "  ".join("%.2f:%d" % (t, sum(r["res"][t] for r in R)) for t in TOL), time.time() - t0))
