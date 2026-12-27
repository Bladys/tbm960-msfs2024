import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente, bpy
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); L = []
for o in bpy.data.objects:
    if o.type == "MESH": L.append((sum(len(p.vertices) - 2 for p in o.data.polygons), o.name, o.get("cote", "")))
print("total", sum(l[0] for l in L), " commun", sum(l[0] for l in L if not l[2]), " g", sum(l[0] for l in L if l[2] == "g"), " d", sum(l[0] for l in L if l[2] == "d"))
print("; ".join("%s%s %d" % (n, "(" + c + ")" if c else "", t) for t, n, c in sorted(L, reverse=True)))
