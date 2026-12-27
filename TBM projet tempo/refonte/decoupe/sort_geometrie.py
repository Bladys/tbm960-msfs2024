# -*- coding: utf-8 -*-
"""Geometrie du fichier maitre du fuselage en tableaux (lecture seule), pour les essais hors de Blender.
blender --background --python sort_geometrie.py -- <fichier .blend> <visibles.npz> <sortie.npz>
Par coin de triangle : C (sommet), N (normale), U (texture) ; par triangle : F (polygone), Q (piece), vu ; par sommet : P (metres, repere du modele : x gauche, y haut, z nez)."""
import sys, os, json
sys.dont_write_bytecode = True
S = os.environ["SF"]; sys.path.insert(0, S)
import bpy
import numpy as np
import msfs, exportation as X
B, VISI, SORTIE = sys.argv[sys.argv.index("--") + 1:][:3]
msfs.active(); bpy.ops.wm.open_mainfile(filepath=B); z = np.load(VISI)


def lis(col, prop, k, t=np.float32):
    a = np.zeros(len(col) * k, t); col.foreach_get(prop, a); return a.reshape(-1, k) if k > 1 else a


A3 = np.array(X.VERS_BLENDER, float)[:3, :3]                                       # repere du nez -> Blender (rotation pure)
P, C, N, U, F, Q, V, noms, k = [], [], [], [], [], [], [], [], 0
for o in sorted((o for o in bpy.data.objects if o.type == "MESH" and len(o.data.polygons)), key=lambda o: o.name):
    me = o.data; me.calc_loop_triangles(); t = lis(me.loop_triangles, "loops", 3, np.int32); pol = lis(me.loop_triangles, "polygon_index", 1, np.int32); vi = lis(me.loops, "vertex_index", 1, np.int32)
    n = np.zeros(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", n); n = n.reshape(-1, 3); u = lis(me.uv_layers["UVMap"].data, "uv", 2)
    p = lis(me.vertices, "co", 3).astype(float) @ A3; P.append(p); C.append(vi[t] + k); N.append((n @ A3)[t]); U.append(u[t]); F.append(pol); Q.append(np.full(len(t), len(noms), np.int32)); noms.append(o.name); k += len(p)
    v = z[o.name] if o.name in z.files else np.ones(len(me.polygons), bool); V.append(v[pol])
np.savez(SORTIE, P=np.concatenate(P), C=np.concatenate(C), N=np.concatenate(N).astype(np.float32), U=np.concatenate(U), F=np.concatenate(F), Q=np.concatenate(Q), vu=np.concatenate(V), noms=np.array(noms))
print("sommets", k, "triangles", sum(len(c) for c in C), "pieces", len(noms), "matrice", A3.tolist())
