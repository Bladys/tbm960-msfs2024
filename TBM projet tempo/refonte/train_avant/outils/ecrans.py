# -*- coding: utf-8 -*-
"""Pieces voisines du puits du train avant (peau du ventre, cloison pare-feu, capot du bas) : liste, puis triangles proches ranges dans un petit fichier qui sert d'ecran au calcul des faces cachees et aux mesures d'affleurement.
bl ecrans.py liste                        noms, bornes et triangles des objets proches
bl ecrans.py <sortie.npz> nom1,nom2,...   ecrit P (n, 3, 3) en pouces, repere H, et le nom de chaque triangle"""
import sys, os
sys.dont_write_bytecode = True
import bpy
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; J = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "avion", "projet"); IN = .0254
D = {}
for f in ("TBM960_FUSELAGE.blend", "TBM960_MOTEUR.blend"):
    p = os.path.join(J, f)
    if not os.path.exists(p): print("absent", p); continue
    with bpy.data.libraries.load(p, link=False) as (src, dst): dst.objects = [n for n in src.objects]
    for o in dst.objects:
        if o is None or o.type != "MESH" or not len(o.data.polygons): continue
        me = o.data; me.calc_loop_triangles(); c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); M = np.array(o.matrix_world); q = o
        c = c @ M[:3, :3].T + M[:3, 3]; h = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; t = np.zeros(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); T = h[t.reshape(-1, 3)]
        lo, hi = T.min(1), T.max(1); k = (hi[:, 0] > -27) & (lo[:, 0] < 27) & (hi[:, 1] > -40) & (lo[:, 1] < 30) & (hi[:, 2] > -120) & (lo[:, 2] < -20)
        if k.any(): D[f[7:-6] + ":" + o.name] = (T[k], o.get("os", ""), o.get("groupe", ""), T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0))
if A[0] == "liste":
    for n, (T, os_, g, lo, hi) in sorted(D.items(), key=lambda x: -len(x[1][0])): print("%-44s os %-14s %6d tri  min %s max %s" % (n[:44], os_, len(T), lo.round(1), hi.round(1)))
else:
    L = A[1].split(","); K = [n for n in D if any(n == l or (l.endswith("*") and n.startswith(l[:-1])) for l in L)]; print("pris :", [(n, len(D[n][0])) for n in K]); P = np.concatenate([D[n][0] for n in K]).astype(np.float32); np.savez_compressed(A[0], P=P, nom=np.concatenate([np.full(len(D[n][0]), i, np.int16) for i, n in enumerate(K)]), noms=np.array(K)); print(len(P), "triangles", os.path.getsize(A[0] if A[0].endswith(".npz") else A[0] + ".npz") // 1024, "Ko")
