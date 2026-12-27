import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/cabine/src")
import file_attente, bpy
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); L=[]
for o in bpy.context.scene.objects:
    if o.type=="MESH" and o.name.startswith("CABINE_"): m=o.data; m.calc_loop_triangles(); L.append((len(m.loop_triangles),o.name))
L.sort(reverse=True); print("TOTAL",sum(l[0] for l in L)); print("; ".join("%s %d"%(n,t) for t,n in L))
