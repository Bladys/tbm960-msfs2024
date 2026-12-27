import bpy, sys
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); T={}
for o in bpy.data.objects:
    if o.type=="MESH" and o.name.split("_")[0] in ("SOUTE","GPU","CARB","ETIQUETTE"): T[o.name]=sum(len(p.vertices)-2 for p in o.data.polygons)
for n,t in sorted(T.items(),key=lambda x:-x[1]): print("TRI",t,n)
print("TRI total",sum(T.values()))
