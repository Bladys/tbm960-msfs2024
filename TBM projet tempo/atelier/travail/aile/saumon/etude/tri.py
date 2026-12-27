import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); L = []
for o in bpy.data.objects:
    if o.type == "MESH": o.data.calc_loop_triangles(); L.append((len(o.data.loop_triangles), o.name))
L.sort(reverse=True); print("TRI", sum(n for n, _ in L), " ".join("%s:%d" % (b.replace("SAUMON_", ""), n) for n, b in L))
