import bpy; bpy.ops.wm.open_mainfile(filepath="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/sortie/pieces6_porte.blend")
for o in bpy.data.objects:
    if o.type=="MESH": print(o.name,dict(o.items()),len(o.data.polygons),[round(v,2) for v in o.location],round(o.scale[0],3),round(o.dimensions[0],3))
