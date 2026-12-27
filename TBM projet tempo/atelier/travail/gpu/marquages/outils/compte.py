import sys; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0]=[W+"commun",W+"gpu"]
import chemin, file_attente, bpy, pieces_gpu_marquages as PM
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1]); M={"ETIQUETTE_"+d["nom"].upper() for d in PM.DECORS}; a=b=0; L=[]
for o in bpy.data.objects:
    if o.name.startswith("ETIQUETTE_"):
        o.data.calc_loop_triangles(); n=len(o.data.loop_triangles); L.append((n,o.name,o.name in M,o.get("os"))); a+=n*(o.name in M); b+=n*(o.name not in M)
print("les miennes",a,"; celles des autres modules",b)
for q in sorted(L,reverse=True)[:12]: print("  ",q)
print("  groupes :",{q[3] for q in L if q[2]})
