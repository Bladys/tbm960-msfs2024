import bpy, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1]); t=0
for o in sorted(bpy.data.objects,key=lambda o:o.name):
    if o.type=="MESH":
        o.data.calc_loop_triangles(); n=len(o.data.loop_triangles); t+=n; print("LISTE",o.name,"|",o.get("os"),"|",o.get("libelle"),"|",n)
print("LISTE total",t)
