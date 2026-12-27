# -*- coding: utf-8 -*-
"""Ou sont les bords ouverts d'un objet (repere T)."""
import sys, bpy, bmesh
sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import numpy as np, cotes_train as K
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); o = bpy.data.objects[A[1]]; b = bmesh.new(); b.from_mesh(o.data); I = np.linalg.inv(K.T2H)
def T(v): p = np.array([v.co.x, v.co.z, -v.co.y]) / .0254; return I[:3, :3] @ p + I[:3, 3]
L = [e for e in b.edges if len(e.link_faces) == 1]; reste = set(L)
while reste:
    e = reste.pop(); g = [e]; pile = [e]
    while pile:
        x = pile.pop()
        for v in x.verts:
            for y in v.link_edges:
                if y in reste: reste.discard(y); g.append(y); pile.append(y)
    P = np.array([T(v) for e in g for v in e.verts]); print("BORD", len(g), "min", P.min(0).round(3), "max", P.max(0).round(3))
C = 0; F = set(b.faces)
while F:
    f = F.pop(); pile = [f]; n = 1; P = [f.calc_center_median()]
    while pile:
        x = pile.pop()
        for e in x.edges:
            for y in e.link_faces:
                if y in F: F.discard(y); pile.append(y); n += 1
    class Q: pass
    q = Q(); q.co = P[0]; print("COQUE", n, T(q).round(2))
