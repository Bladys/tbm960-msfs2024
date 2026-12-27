# -*- coding: utf-8 -*-
"""Places de la bande antiderapante sur la planche AILE, pour livree_rs/outils/antiderapant.py : une ligne BOITES = (...) a recopier apres le dernier rangement des planches.
bl boites_marche.py -- <projet>/TBM960_AILES.blend   (u0, v0, u1, v1 en texels de 4096, v compte depuis le haut de l'image)"""
import bpy, sys
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); B = []
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith("AILE_MARCHE") or o.name.endswith(".D") or not len(o.data.polygons): continue
    me = o.data; u = np.zeros(2 * len(me.loops)); me.uv_layers["UVMap"].data.foreach_get("uv", u); u = u.reshape(-1, 2); u = np.c_[u[:, 0], 1 - u[:, 1]] * 4096; pol = [np.array(p.loop_indices) for p in me.polygons]; g = list(range(len(pol)))
    def r(i):
        while g[i] != i: g[i] = g[g[i]]; i = g[i]
        return i
    vu = {}
    for i, l in enumerate(pol):                                                 # ilots : faces qui partagent un coin d'image
        for k in l:
            c = tuple(np.round(u[k], 1)); j = vu.setdefault(c, i); g[r(i)] = r(j)
    I = {}
    for i, l in enumerate(pol): I.setdefault(r(i), []).append(l)
    for L in I.values(): q = u[np.concatenate(L)]; B.append(tuple(int(x) for x in (np.floor(q[:, 0].min()), np.floor(q[:, 1].min()), np.ceil(q[:, 0].max()), np.ceil(q[:, 1].max()))))
    print(o.name, len(pol), "faces, atlas", o.get("atlas"), "ilots", len(I))
B.sort(key=lambda b: -(b[2] - b[0]) * (b[3] - b[1])); print("BOITES = (%s)" % ", ".join(map(str, B)))
