# -*- coding: utf-8 -*-
"""Controle du juge : morceaux flottants, coques ouvertes, faces retournees. Lecture seule.
bl analyse.py <fichier.blend> <sortie.json>   repere H en pouces (x gauche, y haut, s arriere)."""
import sys, json, collections
sys.dont_write_bytecode = True
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
F, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.open_mainfile(filepath=F)
IN = .0254
H = lambda v: (round(v.x / IN, 2), round(v.z / IN, 2), round(v.y / IN - 3.85, 2))      # x, y, s
C = []      # composantes
objs = [o for o in bpy.data.objects if o.type == "MESH"]
info = []
for o in objs:
    me = o.data; M = o.matrix_world; me.calc_loop_triangles()
    co = [M @ v.co for v in me.vertices]
    key = {}; rep = []
    for p in co:
        k = (round(p.x * 40000), round(p.y * 40000), round(p.z * 40000))
        rep.append(key.setdefault(k, len(key)))
    pts = [None] * len(key)
    for i, p in enumerate(co): pts[rep[i]] = p
    par = list(range(len(key)))
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    tris = [tuple(rep[i] for i in t.vertices) for t in me.loop_triangles]
    mats = [t.material_index for t in me.loop_triangles]
    for a, b, c in tris:
        ra = find(a)
        for x in (b, c):
            rx = find(x)
            if rx != ra: par[rx] = ra
    G = collections.defaultdict(list)
    for t, m in zip(tris, mats): G[find(t[0])].append((t, m))
    info.append(dict(nom=o.name, parent=o.parent.name if o.parent else None, module=o.get("module"), tris=len(tris), morceaux=len(G)))
    for L in G.values():
        idx = {}
        for t, _ in L:
            for i in t: idx.setdefault(i, len(idx))
        V = [None] * len(idx)
        for i, j in idx.items(): V[j] = pts[i]
        T = [tuple(idx[i] for i in t) for t, _ in L if len(set(t)) == 3]
        if not T: continue
        E = collections.Counter(); D = collections.Counter()
        for a, b, c in T:
            for u, v in ((a, b), (b, c), (c, a)): E[(min(u, v), max(u, v))] += 1; D[(u, v)] += 1
        bord = sum(1 for n in E.values() if n == 1)
        cen = sum(V, Vector()) / len(V)
        vol = sum((V[a] - cen).dot((V[b] - cen).cross(V[c] - cen)) for a, b, c in T) / 6 / IN ** 3
        lo = Vector((min(p.x for p in V), min(p.y for p in V), min(p.z for p in V))); hi = Vector((max(p.x for p in V), max(p.y for p in V), max(p.z for p in V)))
        mi = L[0][1]; mat = me.materials[mi].name if mi < len(me.materials) and me.materials[mi] else None
        C.append(dict(o=o.name, V=V, T=T, lo=lo, hi=hi, bord=bord, vol=vol, mat=mat, cen=cen))
print("composantes", len(C))
TOL = .05 * IN
for c in C: c["bvh"] = BVHTree.FromPolygons([tuple(p) for p in c["V"]], c["T"])
# paires candidates par grille
CEL = 2 * IN; grid = collections.defaultdict(list)
big = []
for i, c in enumerate(C):
    r = [range(int((c["lo"][k] - TOL) // CEL), int((c["hi"][k] + TOL) // CEL) + 1) for k in range(3)]
    if len(r[0]) * len(r[1]) * len(r[2]) > 3000: big.append(i); continue
    for a in r[0]:
        for b in r[1]:
            for d in r[2]: grid[(a, b, d)].append(i)
par = list(range(len(C)))
def find(a):
    while par[a] != a: par[a] = par[par[a]]; a = par[a]
    return a
def near(i, j):
    A, B = C[i], C[j]
    if any(A["lo"][k] > B["hi"][k] + TOL or B["lo"][k] > A["hi"][k] + TOL for k in range(3)): return False
    if A["bvh"].overlap(B["bvh"]): return True
    for X, Y in ((A, B), (B, A)):
        for p in X["V"]:
            if any(p[k] < Y["lo"][k] - TOL or p[k] > Y["hi"][k] + TOL for k in range(3)): continue
            if Y["bvh"].find_nearest(p, TOL)[0] is not None: return True
    return False
seen = set()
for L in list(grid.values()):
    for x in range(len(L)):
        for y in range(x + 1, len(L)):
            i, j = L[x], L[y]
            if (i, j) in seen: continue
            seen.add((i, j))
            if find(i) != find(j) and near(i, j): par[find(i)] = find(j)
for i in big:
    for j in range(len(C)):
        if i != j and find(i) != find(j) and near(i, j): par[find(i)] = find(j)
G = collections.defaultdict(list)
for i in range(len(C)): G[find(i)].append(i)
grp = sorted(G.values(), key=lambda L: -sum(len(C[i]["T"]) for i in L))
flott = []
for L in grp[1:]:
    lo = [min(C[i]["lo"][k] for i in L) for k in range(3)]; hi = [max(C[i]["hi"][k] for i in L) for k in range(3)]
    cen = Vector([(lo[k] + hi[k]) / 2 for k in range(3)])
    # distance au reste
    best = 9e9; vois = None
    mine = set(L)
    pts = [p for i in L for p in C[i]["V"]][::max(1, sum(len(C[i]["V"]) for i in L) // 300)]
    for j, c in enumerate(C):
        if j in mine or any(lo[k] > c["hi"][k] + 3 * IN or c["lo"][k] > hi[k] + 3 * IN for k in range(3)): continue
        for p in pts:
            r = c["bvh"].find_nearest(p, min(best, 3 * IN))
            if r[0] is not None and r[3] < best: best = r[3]; vois = c["o"]
    flott.append(dict(objets=sorted(set(C[i]["o"] for i in L)), mats=sorted(set(str(C[i]["mat"]) for i in L))[:4], tris=sum(len(C[i]["T"]) for i in L), centre=H(cen), taille=[round((hi[k] - lo[k]) / IN, 2) for k in range(3)], ecart=round(best / IN, 3) if best < 9e9 else None, voisin=vois))
ouv = [dict(o=c["o"], mat=c["mat"], tris=len(c["T"]), bord=c["bord"], centre=H(c["cen"]), taille=[round((c["hi"][k] - c["lo"][k]) / IN, 2) for k in range(3)]) for c in C if c["bord"]]
inv = [dict(o=c["o"], mat=c["mat"], tris=len(c["T"]), vol=round(c["vol"], 4), centre=H(c["cen"])) for c in C if not c["bord"] and c["vol"] < -0.002]
json.dump(dict(objets=info, flottants=flott, ouvertes=ouv, retournees=inv, nb=len(C), groupes=len(grp)), open(OUT, "w", encoding="utf-8"), indent=0)
print("RESULTAT flottants", len(flott), "coques ouvertes", len(ouv), "retournees", len(inv))
