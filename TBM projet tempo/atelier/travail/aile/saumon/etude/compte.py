import sys, bpy
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); L=[]
for o in bpy.data.objects:
    if o.type=="MESH": o.data.calc_loop_triangles(); L.append((len(o.data.loop_triangles),o.name,o.get("cote","")))
print("RES",sorted(L,reverse=True))
