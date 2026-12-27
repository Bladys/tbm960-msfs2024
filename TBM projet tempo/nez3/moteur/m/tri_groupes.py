import sys, bpy, collections
for f in sys.argv[sys.argv.index("--")+1:]:
    bpy.ops.wm.open_mainfile(filepath=f); c = collections.Counter()
    for o in bpy.data.objects:
        if o.type == "MESH": c[o.get("groupe")] += sum(len(p.vertices) - 2 for p in o.data.polygons)
    print("TRI", f[-40:], dict(c))
