import bpy,sys,json,os
import numpy as np
a=sys.argv[sys.argv.index("--")+1:]; proj,T=a[0],a[1]
bpy.ops.wm.open_mainfile(filepath=os.path.join(proj,"TBM960_ENSEMBLE.blend"),load_ui=False)
R={}
for o in bpy.data.objects:
    if o.type!="MESH" or not any(k in o.name for k in ("OUIES_VENTRE","TRAPPE_PORTE_G","TRAPPE_PORTE_D","TRAPPE_MASTIC","MASTIC_LEVRE","MASTIC")): continue
    me=o.data
    if not me.uv_layers: continue
    uv=me.uv_layers[0].data; M=o.matrix_world; L=[]
    for p in me.polygons:
        q=[tuple(uv[i].uv) for i in p.loop_indices]; c=M@p.center; n=(M.to_3x3()@p.normal); L.append((round(c.x,4),round(c.y,4),round(c.z,4),round(n.x,3),round(n.y,3),round(n.z,3),round(p.area,6),[[round(u,5),round(v,5)] for u,v in q],p.material_index,[[round(x,4) for x in (M@me.vertices[k].co)] for k in p.vertices]))
    R[o.name]=dict(mats=[m.name if m else None for m in me.materials],f=L)
    print("ILOT",o.name,len(L),R[o.name]["mats"])
json.dump(R,open(os.path.join(T,"ilots.json"),"w")); print("ILOTS OK")
