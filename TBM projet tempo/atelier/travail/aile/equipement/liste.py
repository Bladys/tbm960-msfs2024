import sys, os
sys.path.insert(0, os.environ.get("CO", "") or "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente, bpy
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); L = []
for o in bpy.data.objects:
    if o.type == "MESH" and o.get("module") == "equipement": o.data.calc_loop_triangles(); L.append((len(o.data.loop_triangles), o.name, o.get("cote", "")))
L.sort(reverse=True); print("TOTAL", sum(q[0] for q in L)); print("LISTE " + " | ".join("%d %s%s" % (n, a, ("(" + c + ")") if c else "") for n, a, c in L))
