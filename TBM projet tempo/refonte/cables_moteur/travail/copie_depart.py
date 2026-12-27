import bpy, sys, os, shutil
F, S = sys.argv[sys.argv.index("--") + 1:][:2]; bpy.ops.wm.open_mainfile(filepath=F); bpy.ops.file.make_paths_absolute(); D = os.path.join(os.path.dirname(S), "texture_depart"); os.makedirs(D, exist_ok=True); n = 0
for i in bpy.data.images:
    if i.source != "FILE" or not i.filepath: continue
    p = bpy.path.abspath(i.filepath); q = os.path.join(D, os.path.basename(p)); shutil.copy2(p, q); i.filepath = q; n += 1
bpy.ops.wm.save_as_mainfile(filepath=S, copy=True, relative_remap=False); print("textures gardees", n)
