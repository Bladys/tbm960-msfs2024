# -*- coding: utf-8 -*-
"""perce.py -- ens.blend [pixels=vue:x:y:W,...] : rayons lances depuis les vues types. Compte ce que chaque rayon rencontre d'abord : face avant, face vue de DOS (invisible dans le simulateur), ou rien alors qu'il entre par l'ouverture"""
import sys, collections, numpy as np
W_ = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.dont_write_bytecode = True; sys.path[:0] = [W_ + "commun", W_ + "aile"]
import chemin, file_attente, bpy, famille as FA, cotes_aile as G
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; Q = dict(a.split("=", 1) for a in A[1:]); bpy.ops.wm.open_mainfile(filepath=A[0])
OB = [o for o in bpy.context.scene.objects if o.type == "MESH" and "os" in o and o.get("cote", "") in ("", "g")]; V, F, N, k = [], [], [], 0
for o in OB:
    M = o.matrix_world; me = o.data; q = [M @ v.co for v in me.vertices]; V += [Vector((v.x, v.z, -v.y)) / .0254 for v in q]; F += [tuple(k + i for i in p.vertices) for p in me.polygons]; N += [(o.name, me.materials[p.material_index].name if me.materials else "") for p in me.polygons]; k += len(q)
T = BVHTree.FromPolygons(V, F, epsilon=0.0); print("pieces", len(OB), "faces", len(F))
O = np.array(G.OUVERTURE_TRAIN, float)
def dedans(x, a):
    b = np.roll(O, -1, 0); c = ((O[:, 1] > a) != (b[:, 1] > a)) & (x < (b[:, 0] - O[:, 0]) * (a - O[:, 1]) / (b[:, 1] - O[:, 1] + 1e-12) + O[:, 0]); return c.sum() % 2 == 1
def camera(vue):
    c, d, large = FA.VUES[vue][:3]; f = FA.VUES[vue][3] if len(FA.VUES[vue]) > 3 else 85; z = Vector(d).normalized(); x = Vector((0, 1, 0)).cross(z).normalized(); y = z.cross(x); return Vector(c) + z * large * f / 36, x, y, z, f
def suit(p, d):
    """liste des rencontres jusqu'a la premiere face avant : (piece, matiere, avant ?, point)"""
    L = []
    for _ in range(12):
        h, n, i, _d = T.ray_cast(p, d)
        if h is None: return L
        L.append((*N[i], n.dot(d) < 0, h.copy()))
        if n.dot(d) < 0: return L
        p = h + d * .002
    return L
VUES_PRES = {k.split(':')[0]: (tuple(map(float, k.split(':')[1:4])), tuple(map(float, k.split(':')[4:7])), float(k.split(':')[7])) for k in Q.get('v', '').split(',') if k}; FA.VUES = {**FA.VUES, **VUES_PRES}
for t in [t for t in Q.get("pixels", "").split(",") if t]:
    v, px, py, W = t.split(":"); px, py, W = float(px), float(py), float(W); C, x, y, z, f = camera(v); d = (x * ((px + .5) / W - .5) * 36 / f - y * ((py + .5) / W - .4) * 36 / f - z).normalized(); print("pixel", t, [(a, b, "avant" if c else "DOS", tuple(round(float(q), 2) for q in h)) for a, b, c, h in suit(C, d)])
for v in Q.get("vues", "PUITS,PUITS_AR,TRAIN,TRAIN_INT,TRAIN_AR,TRAIN_AV").split(","):
    C, x, y, z, f = camera(v); W = 300; dos, vide, tot, ex = collections.Counter(), 0, 0, {}
    for py in range(int(W * .8)):
        for px in range(W):
            d = (x * ((px + .5) / W - .5) * 36 / f - y * ((py + .5) / W - .4) * 36 / f - z).normalized(); L = suit(C, d); tot += 1
            for a, b, c, h in L[:-1] if L and L[-1][2] else L:
                if not c: dos[(a, b)] += 1; ex.setdefault((a, b), (px * 4, py * 4, tuple(round(float(q), 1) for q in h)))
            if not L or not L[-1][2]:                                             # rien au bout : le rayon est-il entre par l'ouverture ?
                t = np.linspace(20, 260, 1200); X = np.array(C)[None] + t[:, None] * np.array(d)[None]; ok = (X[:, 0] > 28) & (X[:, 0] < 84); X = X[ok]
                if len(X):
                    g = X[:, 1] - G.peau(X[:, 0], X[:, 2], "b", 0)[:, 1]; i = np.nonzero((g[:-1] < 0) & (g[1:] >= 0))[0]
                    if len(i) and dedans(X[i[0], 0], X[i[0], 2]): vide += 1; ex.setdefault("vide", (px * 4, py * 4, X[i[0]].round(1).tolist()))
    print("VUE", v, "rayons", tot, "entres par l'ouverture sans rien rencontrer :", vide, ex.get("vide", "")); [print("    DOS %-26s %-18s %5d  ex. pixel(1200) %s" % (*a, n, ex[a])) for a, n in dos.most_common(14)]
