import bpy, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1]); L = []
for o in bpy.context.scene.objects:
    if o.type == "MESH" and "os" in o: o.data.calc_loop_triangles(); L.append((len(o.data.loop_triangles), o.name, o["os"], o.get("atlas", "?"), "decor" if "decor" in o else "", o.get("libelle", "")))
for l in sorted(L, key=lambda l: (l[4], -l[0])): print("L", *l, sep=" | ")
print("L total", sum(l[0] for l in L), len(L))
