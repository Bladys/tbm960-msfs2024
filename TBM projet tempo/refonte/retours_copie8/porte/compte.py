import bpy,sys
a=sys.argv[sys.argv.index("--")+1:]
for f in a:
    bpy.ops.wm.open_mainfile(filepath=f); t={}
    for o in bpy.data.objects:
        if o.type=="MESH": o.data.calc_loop_triangles(); t[o.name]=len(o.data.loop_triangles)
    print("COMPTE",f[-40:],sum(t.values()),sorted(t.items(),key=lambda x:-x[1])[:26])
