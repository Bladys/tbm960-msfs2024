# voisins.blend + escalier.blend -> tout.blend
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import file_attente, bpy
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/escalier/"
A=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else ["voisins.blend","tout.blend"]
bpy.ops.wm.open_mainfile(filepath=T+A[0])
for o in [o for o in bpy.data.objects if o.get("module")=="escalier"]: bpy.data.objects.remove(o)
with bpy.data.libraries.load(T+"escalier.blend",link=False) as (a,b): b.objects=[n for n in a.objects]
n=0
for o in b.objects:
    if o is not None and o.type=="MESH" and o.get("module")=="escalier": bpy.context.scene.collection.objects.link(o); n+=1
bpy.ops.wm.save_as_mainfile(filepath=T+A[1],compress=True); print("ASSEMBLE",n,"objets ajoutes,",len(bpy.data.objects),"en tout")
