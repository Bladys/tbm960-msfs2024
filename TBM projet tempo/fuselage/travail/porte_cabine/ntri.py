import bpy,sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1]); L=[]
for o in bpy.data.objects:
    if o.type=="MESH" and o.name.startswith(("PC_","pc_","DEC")): o.data.calc_loop_triangles(); L.append((len(o.data.loop_triangles),o.name))
print("TRI",sum(n for n,_ in L),"  ".join("%s %d"%(b,a) for a,b in sorted(L,reverse=True)))
