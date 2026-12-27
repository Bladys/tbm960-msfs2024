import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/src"); sys.dont_write_bytecode = True
import file_attente, bpy
A = sys.argv[sys.argv.index("--") + 1:]; R = []
for f in A:
    bpy.ops.wm.open_mainfile(filepath=f); R.append({o.name: (sum(len(p.vertices) - 2 for p in o.data.polygons), len(o.data.vertices)) for o in bpy.data.objects if o.type == "MESH" and o.get("module") == "vitrage"})
for n in sorted(set(R[0]) | set(R[1])):
    a, b = R[0].get(n, (0, 0)), R[1].get(n, (0, 0))
    if a != b: print("%-28s %6d -> %6d   %+d" % (n, a[0], b[0], b[0] - a[0]))
print("TOTAL", sum(v[0] for v in R[0].values()), sum(v[0] for v in R[1].values()))
