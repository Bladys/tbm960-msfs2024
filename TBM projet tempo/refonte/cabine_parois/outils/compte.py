# -*- coding: utf-8 -*-
"""Triangles par piece : bl compte.py <fichier.blend> <module,module> ; pour un hublot, compte aussi les triangles par finition."""
import sys, bpy
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); M = A[1].split(","); tot = {}
for o in sorted((o for o in bpy.data.objects if o.type == "MESH" and o.get("module") in M), key=lambda o: o.name):
    o.data.calc_loop_triangles(); n = len(o.data.loop_triangles); tot[o["module"]] = tot.get(o["module"], 0) + n; f = {}
    if "HUBLOT_CADRE" in o.name or o["module"] == "cabine_parois":
        nom = [m.name for m in o.data.materials]
        for t in o.data.loop_triangles: k = nom[t.material_index]; f[k] = f.get(k, 0) + 1
    if o["module"] == "cabine_parois" or "HUBLOT" in o.name or "GARNITURE" in o.name: print("COMPTE %-34s %6d  %s" % (o.name, n, " ".join("%s=%d" % kv for kv in f.items())[:150]))
print("COMPTE total", tot)
