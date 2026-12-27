# -*- coding: utf-8 -*-
"""blender --background --python vide.py -- <fichier.blend> <sortie.npz> [tout] : maillages en pouces dans H, pour les mesures hors de Blender (boites autour de mes trois mecanismes)."""
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import file_attente, bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); D = {}; I = []
BO = [((14, -32, -224), (50, 14, -192)), ((14, -32, -130), (32, 5, -114))]
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith("ETIQUETTE_"): continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254
    me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
    if "tout" not in A:
        q = c[t]; lo, hi = q.min(1), q.max(1); g = np.zeros(len(t), bool)
        for a, b in BO: g |= np.all((hi > a) & (lo < b), 1)
        t = t[g]
        if not len(t): continue
        u, inv = np.unique(t, return_inverse=True); c = c[u]; t = inv.reshape(-1, 3)
    n = o.name; D["v_" + n] = c.astype("f4"); D["t_" + n] = t.astype("i4"); I.append("%s|%s|%s" % (n, o.get("os", "FUSELAGE"), o.get("module", "")))
np.savez_compressed(A[1], noms=np.array(I), **D); print(len(I), "objets")
