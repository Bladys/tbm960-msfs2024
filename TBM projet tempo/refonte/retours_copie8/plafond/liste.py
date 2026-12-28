import bpy,sys,numpy as np
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0],load_ui=False)
for o in sorted(bpy.data.objects,key=lambda o:o.name):
    if o.type!="MESH": print(o.name,o.type,o.parent and o.parent.name); continue
    if len(a)>1 and not o.name.startswith(tuple(a[1].split(","))): continue
    M=o.matrix_world; print(o.name,"|",o.parent.name if o.parent else "-",len(o.data.vertices),"u",o.data.users,[c.name for c in o.users_collection],np.round(M.translation,3).tolist(),"ech",np.round(M.to_scale(),3).tolist(),[m.name for m in o.data.materials],[m.type for m in o.modifiers],o.data.shape_keys is not None)
