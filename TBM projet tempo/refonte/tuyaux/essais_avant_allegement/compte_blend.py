import bpy, sys, json
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); R = {}
for o in bpy.data.objects:
    if o.type == "MESH": R[o.name] = sum(len(p.vertices) - 2 for p in o.data.polygons)
json.dump(R, open(a[1], "w"), indent=0, sort_keys=True)
for k in sorted(R): print("TRI", k, R[k])
