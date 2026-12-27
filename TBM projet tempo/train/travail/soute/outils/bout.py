# ce qui depasse hors du caisson et du ventre, objet par objet : bout.py <blend>
import bpy, sys, numpy as np
a=sys.argv[sys.argv.index("--")+1:]; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
bpy.ops.wm.open_mainfile(filepath=a[0])
import cotes_train as K
import pieces_train_soute as S
from pieces_train_soute import *
def pts(o): V=np.array([o.matrix_world@v.co for v in o.data.vertices])/.0254; return np.c_[V[:,0],V[:,2],-V[:,1]]
peau=lambda V: np.array([y_peau(x,z) for x,y,z in V])
D=[o for o in bpy.data.objects if o.type=="MESH" and o.name.startswith(("PUITS_","VENTRE_"))]
for o in sorted(D,key=lambda o:o.name):
    V=pts(o); r=[]
    dans=(V[:,2]<-75.2)&(V[:,2]>-92.6)
    # sous la peau
    q=V[dans]; 
    if len(q):
        e=q[:,1]-peau(q); r.append("peau min %.3f"%e.min())
        k=(np.abs(q[:,0])<7.7)
        if o.name not in("PUITS_CAISSON","PUITS_RAIDISSEURS","PUITS_CORNIERES") and k.any():
            q=q[k]; lim=-92.1+(q[:,1]+10.4)/-15.2*.15; r.append("paroi ar %.3f"%(q[:,2]-lim)[q[:,1]>-24.0].min() if (q[:,1]>-24.0).any() else "")
            r.append("lateral %.3f"%(XI-np.abs(q[:,0])).min()); r.append("plafond %.3f"%min(y_plaf(z)-y for x,y,z in q))
    print("%-26s x %6.2f %6.2f  y %7.2f %7.2f  a %7.2f %7.2f  "%(o.name,V[:,0].min(),V[:,0].max(),V[:,1].min(),V[:,1].max(),V[:,2].min(),V[:,2].max()),"  ".join(r))
V=pts(bpy.data.objects["PUITS_TUYAU_D"]); q=V[(V[:,1]<-23.6)]; print("bas du tuyau droit"); print(np.round(q[np.argsort(q[:,1])][:14],2)); print("peau en bas",[round(y_peau(x,z),3) for x,z in((7.19,-91.665),(7.05,-91.56),(7.4,-91.7))], "ouverture", K.paroi_puits(-91.5) if hasattr(K,"paroi_puits") else "")
for n in ("PUITS_TUYAU_G","PUITS_MASTIC","PUITS_TUYAU_D"):
    V=pts(bpy.data.objects[n]); h=np.array([y_plaf(z)-y for x,y,z in V]); k=np.argsort(h)[:6]; print(n,"plafond",[(np.round(V[i],2).tolist(),round(h[i],3)) for i in k])
    l=XI-np.abs(V[:,0]); k=np.argsort(l)[:5]; print("   lateral",[(np.round(V[i],2).tolist(),round(l[i],3)) for i in k])
