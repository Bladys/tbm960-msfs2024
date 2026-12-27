"""profil du plafond du poste monte (COCKPIT) et des masques contre S"""
import sys,json,numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/porte6/src"); import peau as K
Z=np.load(T+"refonte/porte6/essai_montage/avant.npz"); P=Z["P"]/.0254; meta=json.loads(str(Z["meta"])); c=P.mean(1)
from collections import defaultdict
R=defaultdict(list)
for p in meta:
    if p["module"]!="COCKPIT": continue
    s=slice(p["deb"],p["deb"]+p["n"]); X=P[s]; k=(X[:,:,2].mean(1)<-140)&(X[:,:,1].mean(1)>22)&(np.abs(X[:,:,0].mean(1))<19)
    if k.any(): R[p["noeud"],p["mat"]].append(X[k])
for k,v in sorted(R.items()):
    V=np.concatenate(v).reshape(-1,3); q,e=K.vers_carte(V[::max(1,len(V)//4000)]); print(k,len(V)//3,"x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f e %.0f..%.0f"%(V[:,0].min(),V[:,0].max(),V[:,1].min(),V[:,1].max(),V[:,2].min(),V[:,2].max(),e.min(),e.max()))
# coupe de la coque : pour chaque a et x, hauteur e des faces vues (rayon vertical depuis dessous)
ids=np.concatenate([np.arange(p["deb"],p["deb"]+p["n"]) for p in meta if p["noeud"]=="COCKPIT_COQUE"]); X=P[ids]; lab=np.concatenate([[p["mat"]]*p["n"] for p in meta if p["noeud"]=="COCKPIT_COQUE"])
for x in (0,4,8,10,11.5,13):
    print("x",x,end=" : ")
    for a in np.arange(-148,-173,-1.0):
        A,B,C=X[:,0],X[:,1],X[:,2]; o=np.array([x,a]); d=lambda U,V:(U[:,0]-o[0])*(V[:,2]-o[1])-(U[:,2]-o[1])*(V[:,0]-o[0]); u,v,w=d(B,C),d(C,A),d(A,B); g=((u>0)&(v>0)&(w>0))|((u<0)&(v<0)&(w<0)); g&=X[:,:,1].mean(1)>18
        if not g.any(): print("%g:--"%a,end=" "); continue
        s=u+v+w; y=((u*A[:,1]+v*B[:,1]+w*C[:,1])/np.where(s==0,1,s))[g]; i=np.argmin(y); e=K.vers_carte([[x,y[i],a]])[1][0]; print("%g:%.0f%s"%(a,e,lab[g][i].replace("CKP_COQUE","")[-5:]),end=" ")
    print()
