import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente, bpy
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1]); L = []
for o in bpy.data.objects:
    if o.type == "MESH": o.data.calc_loop_triangles(); L.append((len(o.data.loop_triangles), o.name))
L.sort(reverse=True); r = sum(n for n, m in L if m.startswith("ROUE_")); print("COMPTE roues", r, "reste", sum(n for n, _ in L) - r)
for i in range(0, len(L), 5): print("COMPTE", " | ".join("%5d %-28s" % x for x in L[i:i + 5]))
