# -*- coding: utf-8 -*-
"""pieces ayant des faces dans une boite H (pouces) : boite.py -- ens.blend nom:x0:x1:y0:y1:a0:a1 ... ; ajoute avec=fichier"""
import sys, bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254
L = []
for f in [a[5:] for a in A[1:] if a.startswith("avec=")]:
    with bpy.data.libraries.load(f, link=False) as (s, d): d.objects = list(s.objects)
    for o in d.objects:
        if o and o.type == "MESH" and not o.hide_render: bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
for o in bpy.context.scene.objects:
    if o.type != "MESH": continue
    c = np.zeros(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3); m = np.array(o.matrix_world); c = c @ m[:3, :3].T + m[:3, 3]; H = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; L.append((o.name, o.get("module", "-"), o.get("os", "-"), o.get("cote", ""), H))
for s in A[1:]:
    if s.startswith("avec="): continue
    n, *b = s.split(":"); x0, x1, y0, y1, a0, a1 = map(float, b); print("==", n, b)
    for nom, mo, os_, co, H in L:
        k = (H[:, 0] > x0) & (H[:, 0] < x1) & (H[:, 1] > y0) & (H[:, 1] < y1) & (H[:, 2] > a0) & (H[:, 2] < a1)
        if k.any(): print("  ", nom, "| module", mo, "| os", os_, "| cote", co, "|", int(k.sum()), "sommets | boite", np.round(H[k].min(0), 2), np.round(H[k].max(0), 2))
