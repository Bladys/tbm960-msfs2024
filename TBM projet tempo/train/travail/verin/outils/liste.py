# objets du blend : nom, groupe, triangles, finitions
import bpy, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1]); T=0
for o in sorted((o for o in bpy.data.objects if o.type=="MESH"), key=lambda o:(o.get("os",""),o.name)):
    o.data.calc_loop_triangles(); n=len(o.data.loop_triangles); T+=n; print("OBJ",o.name,o.get("os"),n,[m.name for m in o.data.materials if m][:8], "ref:",str(o.get("ref",""))[:160])
print("TOTAL",T)
