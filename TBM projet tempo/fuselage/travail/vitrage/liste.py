import sys, bpy
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); L=[]
for o in bpy.data.objects:
    if o.type=="MESH" and o.get("module")=="vitrage": o.data.calc_loop_triangles(); L.append((len(o.data.loop_triangles),o.name,o["os"],o["atlas"]))
for l in sorted(L,reverse=True): print("%6d %-28s %-14s %s"%l)
print(sum(l[0] for l in L), len(L))
