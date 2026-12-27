import sys; sys.dont_write_bytecode = True
W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.path[:0] = [W + "/commun", W + "/aile"]
import chemin, file_attente, bpy
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1]); L = []
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.startswith("MVOLET"): o.data.calc_loop_triangles(); L.append((len(o.data.loop_triangles), o.name[7:]))
L.sort(reverse=True); print(" ".join("%s:%d" % (n, c) for c, n in L), "TOTAL", sum(c for c, _ in L))
