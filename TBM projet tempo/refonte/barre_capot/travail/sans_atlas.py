import bpy, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1])
for o in bpy.data.objects:
    if o.type=="MESH" and "atlas" not in o.keys():
        x=[v.co for v in o.data.vertices]; print("SANS", o.name, o.data.name, len(o.data.polygons), [m.name if m else None for m in o.data.materials], [round(sum(c[k] for c in x)/max(1,len(x))/.0254,2) for k in range(3)])
