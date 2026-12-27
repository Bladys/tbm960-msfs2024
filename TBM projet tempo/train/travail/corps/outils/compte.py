import sys, bpy
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); L = []
for o in bpy.data.objects:
    if o.type == "MESH" and "os" in o: o.data.calc_loop_triangles(); L.append((len(o.data.loop_triangles), o.name))
print("COMPTE", sum(n for n, _ in L), " ".join("%s=%d" % (k.replace("CORPS_", ""), n) for n, k in sorted(L, reverse=True)))
