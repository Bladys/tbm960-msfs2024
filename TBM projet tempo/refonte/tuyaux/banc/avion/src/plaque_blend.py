# -*- coding: utf-8 -*-
"""Ajoute dans les fichiers Blender la tole qui couvre la bande sombre le long de la charniere arriere (meme travail que plaque() de allonger_trappes.py) :
    blender -b --factory-startup fichier.blend --python plaque_blend.py -- sortie.blend"""
import bpy, bmesh, sys, os
from mathutils import Vector
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import allonger_trappes as A, allonger_trappes_blend as B
NOM = "tole_charniere"


def pose(o):
    m = o.data
    if m.attributes.get(NOM): return "deja posee"
    R, t, cote = B.carte(o); Ri = np.linalg.inv(R); W = np.array([v.co for v in m.vertices]) @ R.T + t; uv = m.uv_layers.active
    if uv is None: return "sans texture : rien"
    u = np.array([d.uv for d in uv.data]); P, Q, mat = [], [], []
    for f in m.polygons:
        w = W[list(f.vertices)]; c = w.mean(0); n = np.cross(w[1] - w[0], w[2] - w[0]); n = n / max(np.linalg.norm(n), 1e-12); s, ax = A.PLI - c[2], abs(c[0])
        if abs(n[1]) > .9 and .3 < s < A.COUPE + A.RALLONGE and ax < 4.9 and abs(c[1] - A.peau(c[0], c[2])) < .06: P += [w[i] for i in range(len(w))]; Q += [u[i] for i in f.loop_indices]; mat.append(f.material_index)
    if len(mat) < 1: return "panneau simplifie : rien"
    P, Q = np.array(P), np.array(Q); K = np.linalg.lstsq(np.c_[np.abs(P[:, 0]), P[:, 2], np.ones(len(P))], Q, rcond=None)[0]; k = max(set(mat), key=mat.count); nv, nl, nf = len(m.vertices), len(m.loops), len(m.polygons)
    q, w = [], []
    for a, b, d, e in A.PLAQUE:
        for x, r in ((a, d), (b, d), (b, e), (a, e)): y = A.PLI - r; q.append((cote * x, A.peau(x, y) - A.DESSOUS, y)); w.append(np.array([9.86 - x, A.PLI - (.7 + 4.4 * r / 12.17), 1]) @ K)
    L = (np.array(q) - t) @ Ri.T; n = len(A.PLAQUE); b = bmesh.new(); b.from_mesh(m); lu = b.loops.layers.uv.active; marque = b.faces.layers.bool.new(NOM)
    for j in range(n):
        i = [4 * j + z for z in range(4)]; no = np.cross(np.subtract(q[i[1]], q[i[0]]), np.subtract(q[i[2]], q[i[0]]))[1]
        if no > 0: i = i[::-1]                                        # face tournee vers le bas
        f = b.faces.new([b.verts.new(Vector(L[v])) for v in i]); f.material_index = k; f.smooth = False; f[marque] = True
        for l, v in zip(f.loops, i): l[lu].uv = w[v]
    b.to_mesh(m); b.free(); m.update(); return "%d toles, materiau %s, %d -> %d faces" % (n, m.materials[k].name if m.materials else "-", nf, len(m.polygons))


F = [(o.name, pose(o)) for o in list(bpy.data.objects) if o.type == "MESH" and (o.name.startswith(("TRAIN_PORTE_D_MESH", "TRAIN_PORTE_G_MESH")) or o.name in ("TRAPPE_PORTE_D", "TRAPPE_PORTE_G"))]
for f in F: print("TOLE", *f)
if "--" in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index("--") + 1], copy=True, compress=True); print("TOLE enregistre")
