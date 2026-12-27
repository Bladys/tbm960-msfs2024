# triangles et sommets par piece d'un fus1.blend : bl compte.py <blend> [filtre]
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); L = []
for o in bpy.data.objects:
    if o.type == "MESH" and (len(a) < 2 or any(o.name.startswith(k) for k in a[1].split(","))): L.append((sum(len(p.vertices) - 2 for p in o.data.polygons), len(o.data.vertices), o.name, o.get("module", "")))
L.sort(reverse=True); print("TOTAL", sum(x[0] for x in L), len(L))
print("  ".join("%s %d" % (x[2], x[0]) for x in L))
