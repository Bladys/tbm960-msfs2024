# forme exacte de la collerette existante (SIE_023_02) : plan, anneaux, facettes
import sys,json,numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/porte6/src"]; import peau as K
Z=np.load(T+"refonte/porte6/src/travail/cab_montage/avant.npz"); P=Z["P"]/.0254; meta=json.loads(str(Z["meta"])); np.set_printoptions(linewidth=200,suppress=True)
def pts(n): return np.unique(np.round(np.concatenate([P[p["deb"]:p["deb"]+p["n"]] for p in meta if p["noeud"]==n]).reshape(-1,3),4),axis=0)
u=pts("SIE_023_02"); m=pts("SIE_023_02_MASQUE"); q,e=K.vers_carte(u); g=q[:,1]>-155.5; u=u[g]; c=u.mean(0)
# plan : 28 points les plus loin de l'axe, par iterations
n=K.normale(K.vers_carte(c[None])[0])[0]
for _ in range(30):
    x=np.cross([0,1,0],n); x/=np.linalg.norm(x); y=np.cross(n,x); L=(u-c)@np.stack([x,y,n],1); r=np.hypot(L[:,0],L[:,1]); h=L[:,2]; top=h>h.max()-.02
    if _<1 or top.sum()<20: top=np.argsort(-r)[:56] if _%2==0 else h>np.sort(h)[-28]-1e-3
    w=u[top]; s=np.linalg.svd(w-w.mean(0))[2][2]; s*=np.sign(s@n)
    if abs(s@n)>1-1e-12: break
    n=s
print("n",n,"niveaux h (mm) :",{float(k):int(v) for k,v in zip(*np.unique(np.round(h*25.4,1),return_counts=True))})
np.savez(T+"refonte/porte6/src/travail/cab_col8.npz",u=u,m=m,n=n,x=x,y=y,c=c)
for lv in np.unique(np.round(h*25.4,1)):
    k=np.abs(h*25.4-lv)<.06
    if k.sum()<20: continue
    l=L[k]; o=(l[:,:2].min(0)+l[:,:2].max(0))/2; print("niveau",lv,int(k.sum()),"centre",o,"demi-axes mm",(np.ptp(l[:,:2],axis=0)/2*25.4).round(2))
