import bpy
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"
bpy.ops.wm.open_mainfile(filepath=S + "travail/train1.blend"); att = {}
for o in bpy.data.objects:
    if o.type == "MESH":
        for p in o.data.polygons:
            n = o.data.materials[p.material_index].name
            if n.startswith("phare"): att[n] = att.get(n, 0) + len(p.vertices) - 2
print("triangles par finition du phare :", att)
em = ("phare_optique", "phare_filet", "phare_facette", "phare_fond", "phare_diode"); print("emissives", sum(att.get(k, 0) for k in em), " lettres", att.get("phare_lettres"), " puits", att.get("phare_puits"))
bpy.ops.wm.open_mainfile(filepath=S + "projet/TBM960_TRAIN.blend")
for o in bpy.data.objects:
    if o.type == "MESH" and ("phare" in o.get("finitions", "")): print(o.name, "atlas", o["atlas"], "materiau", [m.name for m in o.data.materials], "finitions", o["finitions"], "triangles", sum(len(p.vertices) - 2 for p in o.data.polygons))
