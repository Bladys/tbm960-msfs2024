# -*- coding: utf-8 -*-
"""Lit l'avion simplifie du dossier refs (repere du chariot, pouces) et le range en tableaux, avec le modele de la personne."""
import sys, os
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente, bpy, numpy as np, pickle
FD = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gb23/refs/"; T = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gb23/cable/"
for f, s in (("avion.blend", "avion.pkl"), ("modele_fourni.blend", "fourni.pkl")):
    bpy.ops.wm.open_mainfile(filepath=FD + f); R = {}
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        me = o.data; c = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; H = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254
        me.calc_loop_triangles(); t = np.zeros(3 * len(me.loop_triangles), int); me.loop_triangles.foreach_get("vertices", t); R[o.name] = (H, t.reshape(-1, 3), [m.name for m in me.materials if m])
    pickle.dump(R, open(T + s, "wb")); print("=====", f, len(R))
    for n in sorted(R):
        H, t, m = R[n]
        if f.startswith("avion") and (H[:, 2].min() > -80 and "PRISE" not in n): continue
        print("%-52s %6d tri  lo %s hi %s  %s" % (n, len(t), np.round(H.min(0), 1), np.round(H.max(0), 1), m[:1]))
