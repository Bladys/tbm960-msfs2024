# -*- coding: utf-8 -*-
"""tirpx.py ens.blend vue=x,y,a,dx,dy,da,large px=u:v;u:v [cote=g] [etat=] [avec=avion.blend] : ce que voit la camera de serie.py aux pixels donnes (en 1400 x 1120)"""
import sys, bpy, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente
import famille as FA, mouvement as K
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; Q = dict(a.split("=", 1) for a in A[1:]); bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254
e = K.lit(Q.get("etat", "")); M = K.etat(**e); C = Q.get("cote", "g"); T = []
def prend(o, bouge):
    c = np.zeros(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", c); c = np.c_[c.reshape(-1, 3), np.ones(len(o.data.vertices))] @ np.array(o.matrix_world).T; H = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN
    if bouge and o["os"] not in K.CHAINES: m = M[o["os"]]; H = H @ m[:3, :3].T + m[:3, 3]
    T.append((o.name, BVHTree.FromPolygons([Vector(v) for v in H], [tuple(p.vertices) for p in o.data.polygons]), [(o.material_slots[p.material_index].name if o.material_slots and o.material_slots[p.material_index].material else "-") for p in o.data.polygons], H))
for o in list(bpy.context.scene.objects):
    if o.type != "MESH" or "os" not in o or o.get("cote", "") not in ("", C): continue
    prend(o, True)
if "avec" in Q:
    with bpy.data.libraries.load(Q["avec"]) as (s, t): t.objects = list(s.objects)
    for o in t.objects:
        if o is not None and o.type == "MESH":
            bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    for o in t.objects:
        if o is not None and o.type == "MESH": prend(o, False)
for vue, px in zip(Q["vue"].split("/"), Q["px"].split("/")):
    v = [float(x) for x in vue.split(",")]; ce = np.array(v[:3]); z = np.array(v[3:6]); z /= np.linalg.norm(z); la = v[6]
    zB = np.array([z[0], -z[2], z[1]]); x = np.cross([0, 0, 1], zB); x /= np.linalg.norm(x); y = np.cross(zB, x); H = lambda b: np.array([b[0], b[2], -b[1]]); X, Y = H(x), H(y)
    D = la * float(Q.get("focale", 85)) / 36; O = ce + z * D
    for s in px.split(";"):
        u, w = [float(t) for t in s.split(":")]; p = ce + X * (u / 1400 - .5) * la + Y * (.4 - w / 1400) * la; d = p - O; d /= np.linalg.norm(d); L = []
        for n, b, m, _ in T:
            h = b.ray_cast(Vector(O), Vector(d), 400)
            if h[0] is not None: L.append((h[3], n, m[h[2]], tuple(np.round(h[0], 3)), float(np.dot(np.array(h[1]), d))))
        L.sort(); print(s, [(round(a - D, 2), n, m.split(".")[-1], q, "dos" if k > 0 else "face") for a, n, m, q, k in L[:4]])
