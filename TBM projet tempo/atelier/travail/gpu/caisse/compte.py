import bpy
bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/caisse/caisse.blend",load_ui=False)
L=[]
for o in bpy.data.objects:
    if o.type=="MESH" and o.name.startswith("CAISSE"): o.data.calc_loop_triangles(); L.append((len(o.data.loop_triangles),o.name))
L.sort(reverse=True); print("CPT",sum(a for a,_ in L)); print("CPT"," ".join("%s:%d"%(n[7:],a) for a,n in L))
