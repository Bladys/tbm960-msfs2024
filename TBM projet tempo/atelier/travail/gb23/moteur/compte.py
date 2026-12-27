import sys, os
sys.dont_write_bytecode = True
A = sys.argv[sys.argv.index("--") + 1:]
import bpy
bpy.ops.wm.open_mainfile(filepath=A[0]); L = []
for o in bpy.data.objects:
    if o.type == "MESH" and "os" in o: o.data.calc_loop_triangles(); L.append((len(o.data.loop_triangles), o.name))
print("TRIANGLES", sum(n for n, _ in L)); print("  ".join("%s %d" % (k[4:], n) for n, k in sorted(L, reverse=True)))
