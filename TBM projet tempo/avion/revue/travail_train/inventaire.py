# -*- coding: utf-8 -*-
import sys, os
sys.dont_write_bytecode=True
import bpy
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/projet/TBM960_ENSEMBLE.blend")
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_train/"
SC=bpy.context.scene; C=bpy.data.objects["COMMANDES"]
f=open(T+"inventaire.txt","w",encoding="utf-8")
f.write("COMMANDES "+str({k:C[k] for k in C.keys() if isinstance(C[k],(int,float))})+"\n")
def etat(**k):
    for a,b in k.items(): C[a]=type(C[a])(b)
    C.update_tag(); SC.frame_set(70); bpy.context.view_layer.update()
etat(TRAIN=100,AMORTISSEUR=0)
dg=bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    s="%s\t%s\tparent=%s\tcoll=%s\trender=%s"%(o.name,o.type,o.parent.name if o.parent else "-",",".join(c.name for c in o.users_collection),not o.hide_render)
    if o.type=="MESH":
        e=o.evaluated_get(dg); m=e.data; P=[e.matrix_world@v.co for v in m.vertices]
        if P:
            H=[(p.x/.0254,p.z/.0254,-p.y/.0254) for p in P]
            s+="\tn=%d\tx %.1f/%.1f y %.1f/%.1f a %.1f/%.1f"%((len(P),)+tuple(z for i in range(3) for z in (min(h[i] for h in H),max(h[i] for h in H))))
        s+="\tmat="+",".join(g.material.name if g.material else "-" for g in o.material_slots)
        s+="\tmods="+",".join(x.type+":"+(x.object.name if getattr(x,"object",None) else "") for x in o.modifiers)
    f.write(s+"\n")
f.write("COLLECTIONS\n")
for c in bpy.data.collections: f.write("%s hide_render=%s n=%d\n"%(c.name,c.hide_render,len(c.objects)))
f.close(); print("INVENTAIRE OK")
