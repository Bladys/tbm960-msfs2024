# position des pieces du .blend assemble pour chaque commande a 0 25 50 75 100 % ; ecrit un npz (aucun enregistrement du .blend)
import sys, os, math
import bpy, numpy as np
A=sys.argv[sys.argv.index("--")+1:];bpy.ops.wm.open_mainfile(filepath=A[0]);SC=bpy.context.scene;CMD=bpy.data.objects["COMMANDES"]
print("COMMANDES",{k:CMD[k] for k in CMD.keys() if isinstance(CMD[k],(int,float))})
for k in CMD.keys():
    try:
        u=CMD.id_properties_ui(k).as_dict();print("  ",k,CMD[k],u.get("min"),u.get("max"),u.get("description"))
    except Exception as e: pass
REP={k:CMD[k] for k in CMD.keys() if not k.startswith("_") and isinstance(CMD[k],(int,float))}
for c in bpy.data.collections: c.hide_viewport=False
def pose(e):
    for k,v in REP.items(): CMD[k]=type(v)(e.get(k,v))
    CMD.update_tag();f=90-e.get("pas",19.5);SC.frame_set(int(math.floor(f)),subframe=f-math.floor(f));bpy.context.view_layer.update()
essais=[]
for k in ("PORTE_CABINE","PORTE_PILOTE","COFFRE_AVANT","PRISE_DE_PARC","ISSUE_SECOURS","PORTE_OXYGENE","PORTE_GAUCHE","PORTE_DROITE","BOUCHON_HUILE"):
    for p in (0,25,50,75,100): essais.append((k,p,{k:float(p)}))
for p in (0,25,50,75,100): essais.append(("TRAIN",p,{"TRAIN":float(p),"AMORTISSEUR":0.}))
for p in (0,25,50,75,100): essais.append(("AMORTISSEUR",p,{"TRAIN":100.,"AMORTISSEUR":float(p)}))
for p in (-25,-12,0,12,25): essais.append(("BRAQUAGE",p,{"TRAIN":100.,"AMORTISSEUR":0.,"BRAQUAGE":float(p)}))
for p in (-26,-13,0,17.5,35): essais.append(("DIRECTION",p,{"DIRECTION":float(p)}))
for p in (-30,-15,0,5,10): essais.append(("PROFONDEUR",p,{"PROFONDEUR":float(p)}))
for p in (-9.3,19.5,38.4,60,86.1): essais.append(("pas",p,{"pas":float(p)}))
out={};noms=[o.name for o in bpy.data.objects]
out["noms"]=np.array(noms);out["type"]=np.array([o.type for o in bpy.data.objects]);out["parent"]=np.array([o.parent.name if o.parent else "" for o in bpy.data.objects])
for k,p,e in essais:
    pose(e);dg=bpy.context.evaluated_depsgraph_get()
    M=np.array([np.array(o.evaluated_get(dg).matrix_world) for o in bpy.data.objects]);B=np.full((len(noms),2,3),np.nan)
    for i,o in enumerate(bpy.data.objects):
        if o.type=="MESH":
            ev=o.evaluated_get(dg);me=ev.data;n=len(me.vertices)
            if n:
                v=np.empty(n*3);me.vertices.foreach_get("co",v);v=v.reshape(-1,3)@M[i][:3,:3].T+M[i][:3,3];v=np.stack([v[:,0],v[:,2],-v[:,1]],1);B[i]=v.min(0),v.max(0)
    out["M|%s|%g"%(k,p)]=M;out["B|%s|%g"%(k,p)]=B
np.savez_compressed(A[1],**out);print("ANIM ECRIT",len(essais),len(noms))
