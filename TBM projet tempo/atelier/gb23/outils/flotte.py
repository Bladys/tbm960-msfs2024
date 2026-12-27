# -*- coding: utf-8 -*-
"""Pièces qui flottent, câbles et tuyaux sans bout, sur tout l'ensemble au repos.
  1. chaque morceau (îlot de faces soudées) est relié à ceux dont une face passe à moins de « jeu » mm ; tout ce qui n'est pas relié, de proche en proche, au châssis est signalé ;
  2. pour les câbles, gaines, tuyaux et durites (morceaux longs et minces), distance entre chacun des deux bouts et la pièce la plus proche, autre que le morceau lui-même : un bout libre est signalé.
    blender --background --python flotte.py -- <ens.blend> [jeu=.7] [bout=3]"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "commun"))
import chemin, file_attente, bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

A = sys.argv[sys.argv.index("--") + 1:]; Q = dict(a.split("=", 1) for a in A[1:]); JEU, BOUT = float(Q.get("jeu", .7)), float(Q.get("bout", 3)); bpy.ops.wm.open_mainfile(filepath=A[0]); P, T, IL, NOM = [], [], [], []; nv = 0; ni = 0
for o in sorted([o for o in bpy.data.objects if o.type == "MESH" and "os" in o and o.get("atlas") != "E" and len(o.data.polygons)], key=lambda o: o.name):
    me = o.data; me.calc_loop_triangles(); c = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3) * 1000; t = np.empty(3 * len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
    u, inv = np.unique(np.round(c, 3), axis=0, return_inverse=True); q = inv.reshape(-1)[t]; lab = np.arange(len(u))
    while True:
        n = lab.copy(); np.minimum.at(n, q.ravel(), np.repeat(lab[q].min(1), 3)); n = n[n]
        if (n == lab).all(): break
        lab = n
    ids, k = np.unique(lab[q[:, 0]], return_inverse=True); P.append(u); T.append(q + nv); IL.append(k.reshape(-1) + ni); NOM += [o.name] * len(ids); nv += len(u); ni += len(ids)
P, T, IL = np.vstack(P), np.vstack(T), np.concatenate(IL); arbre = BVHTree.FromPolygons(P.tolist(), T.tolist()); print("ENSEMBLE %d morceaux, %d triangles" % (ni, len(T)), flush=True)
pere = np.arange(ni)


def rac(i):
    while pere[i] != i: pere[i] = pere[pere[i]]; i = pere[i]
    return i


def lie(a, b):
    a, b = rac(a), rac(b)
    if a != b: pere[max(a, b)] = min(a, b)


for a, b in arbre.overlap(arbre):                                                 # morceaux qui se croisent
    if IL[a] != IL[b]: lie(IL[a], IL[b])
aire = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) / 2; ech = [P[T].mean(1)] + [P[T[:, i]] for i in range(3)] + [(P[T[:, i]] + P[T[:, (i + 1) % 3]]) / 2 for i in range(3)]
for S in ech:                                                                     # morceaux qui se touchent
    for i in range(len(T)):
        for _, _, j, _ in arbre.find_nearest_range(Vector(S[i]), JEU):
            if IL[j] != IL[i]: lie(IL[i], IL[j])
R = np.array([rac(i) for i in range(ni)]); B = {}
for i in range(ni): B.setdefault(R[i], []).append(i)
gros = max(B, key=lambda r: len(B[r])); H = lambda p: "x %.0f h %.0f a %.0f" % (p[0], p[2], -p[1]); print("PRINCIPAL %d morceaux reliés entre eux sur %d (jeu %.1f mm)" % (len(B[gros]), ni, JEU))
dehors = [r for r in B if r != gros]; autre = R[IL] == gros; bons = np.nonzero(autre)[0]; ab = BVHTree.FromPolygons(P.tolist(), T[bons].tolist())
for r in sorted(dehors, key=lambda r: -sum(aire[np.isin(IL, B[r])])):
    m = np.isin(IL, B[r]); V = np.unique(T[m]); d = min(ab.find_nearest(Vector(P[v]))[3] for v in V[:: max(1, len(V) // 400)]); print("FLOTTE %-60s %4d triangles, à %.2f mm du reste, vers %s" % (", ".join(sorted({NOM[i] for i in B[r]}))[:60], m.sum(), d, H(P[V].mean(0))))
MOTS = ("CABLE", "GAINE", "DURITE", "TUYAU", "FAISCEAU", "ALTERNATIF", "ROULEAU", "FIL", "TUBE", "FLEXIBLE", "CORDON", "MASSE"); vus = 0
for i in range(ni):
    if not any(w in NOM[i] for w in MOTS): continue
    m = IL == i; q = T[m]; V = np.unique(q); X = P[V]; l = np.ptp(X, axis=0).max()
    if len(V) < 24 or l < 40: continue
    s = np.sqrt(aire[m].sum() / np.pi / max(l, 1));                                # assez long et mince ?
    ix = np.full(len(P), -1); ix[V] = np.arange(len(V)); E = np.unique(np.sort(np.vstack([ix[q[:, [0, 1]]], ix[q[:, [1, 2]]], ix[q[:, [2, 0]]]]), 1), axis=0); w = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1)

    def loin(dep):
        D = np.full(len(V), np.inf); D[dep] = 0
        while True:
            N = D.copy(); np.minimum.at(N, E[:, 0], D[E[:, 1]] + w); np.minimum.at(N, E[:, 1], D[E[:, 0]] + w)
            if np.allclose(N, D, equal_nan=True): return D
            D = N
    a = int(np.argmax(loin(0))); Da = loin(a); b = int(np.argmax(Da)); L = Da[b]; ray = aire[m].sum() / (2 * np.pi * L)
    if L < 8 * ray: continue
    Db = loin(b); vus += 1; res = []
    for D in (Da, Db):
        c = X[D < 2.2 * ray].mean(0); bout = X[D < 2.2 * ray]; dm = 1e9; qui = "?"
        for p in np.vstack([bout, [c]]):
            for _, _, j, d in arbre.find_nearest_range(Vector(p), 25):
                if IL[j] != i and d < dm: dm, qui = d, NOM[IL[j]]
        res.append((dm, qui, H(c)))
    print("%s %-26s long %5.0f Ø %4.1f mm ; bouts : %s" % ("LIBRE " if max(r[0] for r in res) > BOUT else "BOUTS ", NOM[i], L, 2 * ray, " | ".join("%s à %.1f mm de %s" % (h, d, q_) for d, q_, h in res)))
print("BILAN %d groupes flottants, %d câbles et tuyaux regardés" % (len(dehors), vus))
