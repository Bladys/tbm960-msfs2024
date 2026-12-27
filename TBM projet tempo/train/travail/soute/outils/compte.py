import sys; sys.dont_write_bytecode=True
import bpy
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); L=[]
for o in bpy.data.objects:
    if o.type=="MESH" and (len(A)<2 or o.get("module")==A[1]): o.data.calc_loop_triangles(); L.append((len(o.data.loop_triangles),o.name,o.get("os")))
for n,k,g in sorted(L,reverse=True): print("%6d %-24s %s"%(n,k,g))
print("total",sum(l[0] for l in L),len(L),"objets")
