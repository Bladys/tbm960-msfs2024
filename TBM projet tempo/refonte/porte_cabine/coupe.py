# -*- coding: utf-8 -*-
"""Coupe de plusieurs pieces, porte fermee.  bl coupe.py <fichier.blend> <sortie.json> <y=-1.3 | a=-236.6> piece[,piece...]   puis   python coupe_dessin.py sortie.json image.png x0,x1,v0,v1"""
import bpy, sys, json, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); S = {}
for coupe in A[2].split("+"):
    axe, val = coupe.split("="); val = float(val); k = {"y": 1, "a": 2, "x": 0}[axe]; autres = [i for i in (0, 1, 2) if i != k]; R = {}
    for nom in A[3].split(","):
        o = bpy.data.objects.get(nom)
        if o is None: print("absent", nom); continue
        me = o.data; n = len(me.vertices); c = np.empty(3 * n); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3) / .0254; H = np.c_[c[:, 0], c[:, 2], -c[:, 1]]; me.calc_loop_triangles(); t = np.empty(3 * len(me.loop_triangles), int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); h = H[:, k][t] - val; q = (h.min(1) < 0) & (h.max(1) >= 0); L = []
        for tr, hh in zip(t[q], h[q]):
            P = []
            for a, b in ((0, 1), (1, 2), (2, 0)):
                if (hh[a] < 0) != (hh[b] < 0): w = hh[a] / (hh[a] - hh[b]); P.append((H[tr[a]] * (1 - w) + H[tr[b]] * w)[autres].tolist())
            if len(P) == 2: L.append(P)
        R[nom] = L
    S[coupe] = R
json.dump(S, open(A[1], "w")); print("ecrit", A[1], {k: sum(map(len, v.values())) for k, v in S.items()})
