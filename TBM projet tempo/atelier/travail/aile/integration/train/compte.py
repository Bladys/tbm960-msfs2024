# -*- coding: utf-8 -*-
"""triangles par piece de deux fichiers de module"""
import sys; W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "commun", W + "aile"]
import chemin, file_attente, bpy
R = []
for f in sys.argv[sys.argv.index("--") + 1:]:
    bpy.ops.wm.open_mainfile(filepath=f); R.append({o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == "MESH"})
for n in sorted(set().union(*R), key=lambda n: -max(r.get(n, 0) for r in R)):
    v = [r.get(n, 0) for r in R]
    if len(R) == 1 or len(set(v)) > 1 or "tout" in sys.argv: print("%-32s" % n, *("%6d" % x for x in v))
print("%-32s" % "TOTAL", *("%6d" % sum(r.values()) for r in R))
