import bpy, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1]); L = []
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.startswith("PP_"): o.data.calc_loop_triangles(); L.append((len(o.data.loop_triangles), o.name))
print("LISTE", len(L), sum(n for n, _ in L)); [print("LISTE", n, k) for n, k in sorted(L, reverse=True)]
