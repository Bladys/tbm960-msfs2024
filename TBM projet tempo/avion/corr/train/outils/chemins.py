import bpy
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"
for f in ("projet/TBM960_HELICE.blend", "corr/train/avant/projet/TBM960_HELICE.blend", "projet/TBM960_HELICE_EXPORT.blend", "corr/train/avant/projet/TBM960_HELICE_EXPORT.blend", "projet/TBM960_TRAIN.blend"):
    bpy.ops.wm.open_mainfile(filepath=S + f); print("##", f, "objets", len(bpy.data.objects), "images", [(i.filepath, tuple(i.size)) for i in bpy.data.images if i.source == "FILE"][:12])
    for o in bpy.data.objects:
        if o.name.startswith("CLOISON_AV"): print("   ", o.name, len(o.data.polygons), "faces, parent", o.parent.name if o.parent else None, {k: o[k] for k in o.keys() if not k.startswith("_")} if len(o.keys()) < 12 else "")
