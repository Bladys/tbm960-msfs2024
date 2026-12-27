import sys,os; ICI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(ICI,"..","..","src")); import file_attente
import bpy, numpy as np
import atlas as AT
from atlas import coins, ilots, CELLULE, DENSITE
bpy.ops.wm.open_mainfile(filepath=os.path.join(ICI,sys.argv[-1] if sys.argv[-1].endswith(".blend") else "cabine.blend"))
P=[o for o in bpy.data.objects if o.type=="MESH" and len(o.data.polygons)]
print("CELLULE",CELLULE); tot=0; R=[]
for o in P:
    if o.get("atlas") not in ("C",): continue
    me=o.data; C=coins(me); uv=C["uv"]; comp=ilots(C); nc=comp.max()+1; lc=comp[C["fl"]]
    A3,AU=np.bincount(comp,C["a3"],nc),np.bincount(comp,C["au"],nc); prem=np.zeros(nc,np.int64); prem[comp[::-1]]=np.arange(C["nf"])[::-1]
    mn,mx=np.full((nc,2),1e18),np.full((nc,2),-1e18)
    for i in (0,1): np.minimum.at(mn[:,i],lc,uv[:,i]); np.maximum.at(mx[:,i],lc,uv[:,i])
    co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",co); co=co.reshape(-1,3)[C["vi"]]/.0254; m3,M3=np.full((nc,3),1e18),np.full((nc,3),-1e18)
    for i in (0,1,2): np.minimum.at(m3[:,i],lc,co[:,i]); np.maximum.at(M3[:,i],lc,co[:,i])
    r=np.sqrt(np.maximum(A3,1e-9)/np.maximum(AU,1e-9)); rl=np.linalg.norm(M3-m3,axis=1)/np.maximum(np.linalg.norm(mx-mn,axis=1),1e-6); s=np.where((r>.87)&(r<1.15),1.0,np.clip(r,.5*rl,1.3*rl)); noms=[m.name for m in me.materials]
    for i in range(nc):
        fin=noms[C["mi"][prem[i]]]; d=o["densite"]*(2.3 if fin.startswith("decor_") else DENSITE.get(fin,1.0)); e=(mx[i]-mn[i])*s[i]; tot+=float(np.prod(np.maximum(e*d,.15)))
        if max(e)*d>CELLULE*.5: R.append((max(e)*d/CELLULE,o.name,fin,np.round(e,1).tolist(),round(d,3),np.round(m3[i],1).tolist(),np.round(M3[i],1).tolist(),int((comp==i).sum())))
for q in sorted(R,reverse=True): print("%s %.2f %s %s e=%s d=%s  min=%s max=%s faces=%d"%(("TROP" if q[0]>.97 else "    "),*q))
print("aire rangee",round(tot))
