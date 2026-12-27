import sys, bpy
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import file_attente
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1]); t=0
for o in sorted((o for o in bpy.data.objects if o.type=="MESH" and o.get("module")=="karman"), key=lambda o:o.name):
    o.data.calc_loop_triangles(); n=len(o.data.loop_triangles); t+=n; print("%-32s %-16s %s %6d"%(o.name,o["os"],o["atlas"],n))
print("total",t)
