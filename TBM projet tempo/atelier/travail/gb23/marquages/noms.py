import bpy, sys
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for o in bpy.data.objects:
    if o.type == "MESH" and ("decor" in o.name.lower() or "etiq" in o.name.lower()): print(o.name, len(o.data.polygons), {k: str(o[k])[:60] for k in o.keys()}, o.parent.name if o.parent else None)
