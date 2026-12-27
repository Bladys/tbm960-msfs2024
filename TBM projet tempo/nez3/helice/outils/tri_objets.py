import bpy,sys
A=sys.argv[sys.argv.index("--")+1:]; R=[]
for f in A:
    bpy.ops.wm.open_mainfile(filepath=f); R.append({o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in bpy.data.objects if o.type=="MESH" and "groupe" in o})
for n in sorted(set(R[0])|set(R[1])):
    a,b=R[0].get(n,0),R[1].get(n,0)
    if a!=b: print("TRI %-28s %6d -> %6d  %+d"%(n,a,b,b-a))
print("TRI total",sum(R[0].values()),sum(R[1].values()))
