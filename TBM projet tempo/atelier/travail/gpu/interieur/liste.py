import sys
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente, bpy
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1]); T = 0; L = []
for o in bpy.data.objects:
    if o.type == "MESH" and o.get("module") == "interieur": o.data.calc_loop_triangles(); L.append((len(o.data.loop_triangles), o.name))
print(len(L), "objets", sum(n for n, _ in L), "triangles"); print(" | ".join("%s %d" % (b, a) for a, b in sorted(L, reverse=True)))
