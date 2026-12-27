# -*- coding: utf-8 -*-
"""bl controle.py <contexte.blend complet> <forme.blend ou -> <noms.txt> <bouts.json> <sortie.json> [collisions=1]
Mes pieces neuves (forme.blend) dans le compartiment complet : 1. coques ouvertes et normales ; 2. bouts de tubes libres ; 3. coques de mes pieces qui en traversent d'autres."""
import bpy, sys, json, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; ctx, forme, noms, bouts, out = A[:5]; O = dict(a.split("=", 1) for a in A[5:]); IN = .0254
MIENS = open(noms).read().strip().split(","); bpy.ops.wm.open_mainfile(filepath=ctx)
if forme != "-":
    for o in list(bpy.data.objects):
        if o.name in MIENS: o.name = "VIEUX_" + o.name
    with bpy.data.libraries.load(forme) as (a, b): b.objects = [n for n in a.objects if n in MIENS]
    neufs = {o.name.split(".")[0]: o for o in b.objects}
else: neufs = {n: bpy.data.objects[n] for n in MIENS if n in bpy.data.objects}
P2 = lambda v: (round(v[0] / IN, 2), round(v[2] / IN, 2), round(v[1] / IN - 3.85, 2))      # (x, y, s)


def coques(me):
    """liste de (sommets, faces) par coque"""
    n = len(me.vertices); pere = np.arange(n); E = np.zeros(len(me.edges) * 2, int); me.edges.foreach_get("vertices", E); a, b = E.reshape(-1, 2).T
    while True:
        m = np.minimum(pere[a], pere[b]); q = pere.copy(); np.minimum.at(q, pere[a], m); np.minimum.at(q, pere[b], m)
        while (q[q] != q).any(): q = q[q]
        if (q == pere).all(): break
        pere = q
    f0 = np.array([p.vertices[0] for p in me.polygons]); return pere, pere[f0]


R = {"coques": {}, "bouts": [], "collisions": []}; C = {}
for nom, o in neufs.items():
    me = o.data; M = np.array(o.matrix_world); co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; pv, pf = coques(me); nb = np.zeros(len(me.edges), int); k = np.zeros(len(me.loops), int); me.loops.foreach_get("edge_index", k); np.add.at(nb, k, 1)
    ev = np.zeros(len(me.edges) * 2, int); me.edges.foreach_get("vertices", ev); ev = ev.reshape(-1, 2); ouv = set(pv[ev[nb == 1][:, 0]].tolist()); mult = int((nb > 2).sum()); neg = []; par = {}
    for f, p in zip(me.polygons, pf): par.setdefault(int(p), []).append(f.index)
    for p, F in par.items():
        T = [(me.polygons[i].vertices[0], me.polygons[i].vertices[j], me.polygons[i].vertices[j + 1]) for i in F for j in range(1, len(me.polygons[i].vertices) - 1)]; T = np.array(T); X = co[T]; c = X.reshape(-1, 3).mean(0); X = X - c; vol = float((np.cross(X[:, 0], X[:, 1]) * X[:, 2]).sum() / 6)
        C[(nom, p)] = dict(tri=T, co=co, vol=vol, c=c, ferme=p not in ouv, n=len(T), bb=(co[T].reshape(-1, 3).min(0), co[T].reshape(-1, 3).max(0)))
        if vol < -1e-12 and p not in ouv: neg.append((P2(c), len(T)))
    R["coques"][nom] = dict(coques=len(par), ouvertes=[(P2(C[(nom, p)]["c"]), C[(nom, p)]["n"]) for p in par if p in ouv], aretes_a_plus_de_deux_faces=mult, retournees=neg); print("COQUES", nom, len(par), "ouvertes", len(ouv), "aretes multiples", mult, "retournees", len(neg), R["coques"][nom]["ouvertes"][:4], neg[:4])


def arbre(co, T): return BVHTree.FromPolygons([tuple(v) for v in co], [tuple(int(i) for i in t) for t in T])
for k, c in C.items():
    u, inv = np.unique(c["tri"], return_inverse=True); c["arbre"] = arbre(c["co"][u], inv.reshape(-1, 3)); c["som"] = c["co"][u]
AUTRES = {}
for o in bpy.data.objects:
    if o.type != "MESH" or o.name in neufs and neufs[o.name] == o or o.name.startswith("VIEUX_") or o.name.split(".")[0] in MIENS or not len(o.data.polygons): continue
    M = o.matrix_world; AUTRES[o.name] = BVHTree.FromPolygons([M @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
if bouts != "-":
    for n, qui, bout, (x, y, s), (dx, dy, ds), r in json.load(open(bouts, encoding="utf-8")):
        p = Vector((x * IN, (s + 3.85) * IN, y * IN)); d = Vector((dx, ds, dy)).normalized(); t = d.orthogonal().normalized(); w = d.cross(t)      # d : vers le dehors du tube
        Q = [p + (t * math.cos(a) + w * math.sin(a)) * r * IN - d * .02 * IN for a in np.linspace(0, 2 * math.pi, 17)[:-1]]; prop = min(((c["arbre"].find_nearest(q)[3], k) for k, c in C.items() for q in Q[:4] if c["n"] > 60), key=lambda e: e[0])[1]
        L = []
        for nom, tr in [("%s#%d" % k, c["arbre"]) for k, c in C.items() if k != prop] + list(AUTRES.items()):
            h = [tr.find_nearest(q, .6 * IN)[3] for q in Q]; h = [e for e in h if e is not None]
            f = tr.ray_cast(p - d * .05 * IN, d, .30 * IN)[3]
            if h or f is not None: L.append((round(min(h) / IN, 3) if h else 9, round(f / IN - .05, 3) if f is not None else None, nom, len([e for e in h if e < .1 * IN])))
        L.sort(key=lambda e: e[0]); lib = not L or (L[0][0] > .10 and all(e[1] is None for e in L)); R["bouts"].append(dict(n=n, piece=qui, bout=bout, libre=lib, pres=L[:4], coque="%s#%d" % prop)); print("BOUT", n, qui, bout, "LIBRE" if lib else "tenu", L[:3])
if O.get("collisions"):
    for k, c in C.items():
        for nom, tr in AUTRES.items():
            I = c["arbre"].overlap(tr)
            if I: V = c["co"][c["tri"][[i for i, _ in I]]].reshape(-1, 3); R["collisions"].append((len(I), k[0], P2(V.min(0)), P2(V.max(0)), nom))
    R["collisions"].sort(key=lambda e: -e[0])
    for e in R["collisions"][:90]: print("TOUCHE", *e)
json.dump(R, open(out, "w", encoding="utf-8"), indent=0)
