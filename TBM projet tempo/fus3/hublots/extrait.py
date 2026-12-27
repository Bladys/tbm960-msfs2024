# -*- coding: utf-8 -*-
"""Extrait en numpy les pieces de l'issue et les pieces fixes de la cabine voisines : pour chercher la trajectoire hors de Blender."""
import sys
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/src"); import file_attente
import bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; D = {}
for o in bpy.data.objects:
    if o.type != "MESH" or "os" not in o or o.name.startswith("ETIQUETTE_"): continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN
    me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); lo, hi = c.min(0), c.max(0); g = o["os"]
    if g.startswith("ISSUE") or (g == "FUSELAGE" and lo[2] < -140 and hi[2] > -262 and o.get("module") in ("cabine", "porte_cabine", "escalier", "vitrage", "equipements", "peau")):
        D[g + "|" + o.name] = (c, t); print("%-14s %-30s x %6.1f..%6.1f  y %6.1f..%6.1f  a %7.1f..%7.1f  %d tri" % (g, o.name, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], len(t)))
np.savez_compressed(A[1], **{k + "|V": v[0] for k, v in D.items()}, **{k + "|T": v[1] for k, v in D.items()})
