import sys; W=r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.dont_write_bytecode=True; sys.path[:0]=[W+"/commun",W+"/aile"]
import bpy; A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); L=[]
for o in bpy.data.objects:
    if o.type=="MESH" and any(o.name.startswith(p) for p in A[1].split(",")): o.data.calc_loop_triangles(); L.append((len(o.data.loop_triangles),o.name))
print("total",sum(l[0] for l in L)); print("\n".join("%6d %s"%l for l in sorted(L)[::-1]))
