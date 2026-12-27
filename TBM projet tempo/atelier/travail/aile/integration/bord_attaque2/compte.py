# -*- coding: utf-8 -*-
"""compte.py -- a.blend ... : triangles par objet et par matiere"""
import sys, bpy, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente
A = sys.argv[sys.argv.index("--") + 1:]
for f in A:
    bpy.ops.wm.open_mainfile(filepath=f); L = []; print("==", f)
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        me = o.data; me.calc_loop_triangles(); d = {}
        for t in me.loop_triangles:
            m = me.materials[t.material_index].name if me.materials else "-"; d[m] = d.get(m, 0) + 1
        L.append((len(me.loop_triangles), o.name, d))
    L.sort(reverse=True); print("total", sum(l[0] for l in L), "; gauche + commun", sum(l[0] for l in L if not l[1].endswith("_D")))
    for n, k, d in L: print("%6d %-28s %s" % (n, k, " ".join("%s:%d" % (a.split(".")[-1][:18], b) for a, b in sorted(d.items(), key=lambda q: -q[1]))))
