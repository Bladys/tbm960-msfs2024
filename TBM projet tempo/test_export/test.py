import sys, os, bpy
SDK = r"C:\MSFS 2024 SDK\Tools\Blender"
for d in ("modules", "addons"):
    sys.path.insert(0, os.path.join(SDK, d))
print("BLENDER", bpy.app.version_string, "PY", sys.version.split()[0])
try:
    r = bpy.ops.preferences.addon_enable(module="io_scene_gltf2_msfs_2024")
    print("ADDON", r)
except Exception as e:
    print("ADDON ERREUR", repr(e)); raise
print("OPS", [o for o in dir(bpy.ops.msfs2024)][:60])
m = bpy.data.materials.new("essai"); 
print("PROPS", [p for p in dir(m) if p.startswith("msfs_")][:80])
print("TYPES", [ (i.identifier) for i in m.bl_rna.properties["msfs_material_type"].enum_items])
