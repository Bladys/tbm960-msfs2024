import sys
A=sys.argv[sys.argv.index("--")+1:]; sys.dont_write_bytecode=True; sys.path.insert(0,A[0])
import file_attente, bpy
R=[]
for f in A[1:3]:
    bpy.ops.wm.open_mainfile(filepath=f); d={}
    for o in bpy.data.objects:
        if o.type=="MESH" and o.name.startswith(("VITRE","HUBLOT","ISSUE","VIT")): o.data.calc_loop_triangles(); d[o.name]=(len(o.data.loop_triangles),sum(len(p.vertices)-2 for p in o.data.polygons),o.get("module"),len(o.data.materials))
    R.append(d)
for n in sorted(set(R[0])|set(R[1])): print("TRI %-28s base %6s  moi %6s  %s"%(n,R[0].get(n,("-",))[0],R[1].get(n,("-",))[0],R[1].get(n,(0,0,"?"))[1:3]))
print("TRI total",[sum(v[0] for v in r.values()) for r in R],[sum(v[1] for v in r.values()) for r in R])
