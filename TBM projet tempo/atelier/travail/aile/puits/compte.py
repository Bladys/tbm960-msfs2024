import sys; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente, bpy
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); L = []
for o in bpy.data.objects:
    if o.type == "MESH" and "os" in o and (len(A) < 2 or o.get("module") == A[1]): o.data.calc_loop_triangles(); L.append((len(o.data.loop_triangles), o.name, o.get("niv", 0), o["os"], [m.name for m in o.data.materials]))
for n, a, b, c, d in sorted(L, reverse=True): print("%6d %-22s niv %s %-13s %s" % (n, a, b, c, ",".join(d)))
print(sum(q[0] for q in L))
