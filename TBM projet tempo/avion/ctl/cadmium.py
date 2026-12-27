import bpy, sys
f = sys.argv[sys.argv.index("--") + 1]; bpy.ops.wm.open_mainfile(filepath=f); j = bpy.data.materials["cadmium_jaune"]; n = 0
for o in bpy.data.objects:
    for s in o.material_slots:
        if s.material and s.material.name == "cadmium": s.material = j; n += 1
m = bpy.data.materials["cadmium"]; print("CADMIUM", n, "emplacements ; reste", m.users); bpy.data.materials.remove(m); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); print("CADMIUM enregistre")
