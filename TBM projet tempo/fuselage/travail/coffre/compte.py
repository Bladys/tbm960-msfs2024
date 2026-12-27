import sys; sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import file_attente, bpy
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); L = []
for o in bpy.data.objects:
    if o.type == "MESH" and (o.get("module") == "coffre"): o.data.calc_loop_triangles(); L.append((len(o.data.loop_triangles), o.name, o["os"], o["atlas"], o["libelle"]))
for n, a, b, c, l in sorted(L, key=lambda q: -q[0]): print("%6d %-28s %-18s %s %s" % (n, a, b, c, l if len(A) > 1 else ""))
print("TOTAL", sum(q[0] for q in L), len(L), "objets")
