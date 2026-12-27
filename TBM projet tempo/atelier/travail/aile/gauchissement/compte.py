import bpy, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1]); L = []
for o in bpy.data.objects:
    if o.type == "MESH": o.data.calc_loop_triangles(); L.append((len(o.data.loop_triangles), o.name, o.get("cote", "")))
for n, k, c in sorted(L, reverse=True): print("%5d %s %s" % (n, k, c))
