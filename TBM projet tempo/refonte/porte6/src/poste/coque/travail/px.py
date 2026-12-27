import bpy
Q="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/coque/sortie/"
for f in ("coque_bas","coque_plafond"):
    bpy.ops.wm.open_mainfile(filepath=Q+f+".blend",load_ui=False)
    print(f,[(o.name,o.data.get("px_mm"),[m.name for m in o.data.materials]) for o in bpy.data.objects if o.type=="MESH" and o.name in("COQ_PLAFOND","COQ_PAROI_G","COQ_PLANCHER")], "tri",sum(len(p.vertices)-2 for o in bpy.data.objects if o.type=="MESH" for p in o.data.polygons), "PLAF/PAROIS", sum(len(p.vertices)-2 for o in bpy.data.objects if o.type=="MESH" and o.name in("COQ_PLAFOND","COQ_PAROI_G","COQ_PAROI_D") for p in o.data.polygons), [(o.name,o.parent.name if o.parent else None,dict(o.items())) for o in bpy.data.objects if o.name=="COQ_PLAFOND"])
