import bpy,sys
for f in sys.argv[sys.argv.index("--")+1:]:
    bpy.ops.wm.open_mainfile(filepath=f,load_ui=False); print(f[-28:],[o.name for o in bpy.data.objects if "HAUT" in o.name or "PP6" in o.name or "_D" in o.name])
