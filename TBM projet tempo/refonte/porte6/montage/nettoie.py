import bpy,json,sys
f=sys.argv[-1]; bpy.ops.wm.open_mainfile(filepath=f+".blend"); o=set(json.load(open(f+".json",encoding="utf-8"))["ordre"]); r=[x for x in bpy.data.objects if x.name not in o]; print("NOMS ote",[x.name for x in r])
for x in r: bpy.data.objects.remove(x)
bpy.data.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=f+".blend",compress=True); print("NOMS reste",len(bpy.data.objects),len(o))
