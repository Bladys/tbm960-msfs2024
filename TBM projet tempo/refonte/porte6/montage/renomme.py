import bpy,json,sys,re
f=sys.argv[-1]; bpy.ops.wm.open_mainfile(filepath=f+".blend"); j=json.load(open(f+".json",encoding="utf-8")); n=[]
for i,x in enumerate(j["ordre"]):
    y=re.sub(r"\.\d{3}$","",x)
    if y!=x: o=bpy.data.objects[x]; assert y not in bpy.data.objects; o.name=y; o.data.name=y; j["ordre"][i]=y; n.append(y)
print("NOMS renommes",n); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=f+".blend",compress=True); json.dump(j,open(f+".json","w",encoding="utf-8"))
