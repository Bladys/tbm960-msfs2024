# jeu entre l'echelle repliee (MP_*) et la garniture neuve, porte fermee : distance signee des sommets de l'echelle au panneau, dans l'epaisseur e (mm)
import sys; sys.path[:0]=["refonte/porte6/src"]; import numpy as np, peau as K
d=np.load("refonte/retours_copie8/porte/neuf.npz",allow_pickle=True); no=[str(x) for x in d["noms"]]; P,O=d["P"].astype(float),d["O"]; from scipy.spatial import cKDTree
mp=[i for i,n in enumerate(no) if n.startswith("MP_")]; print("pieces d'echelle",len(mp),[no[i] for i in mp][:14])
def dense(T,h=.12):
    n=np.clip(np.ceil(np.linalg.norm(T-np.roll(T,1,1),axis=2).max(1)/h),1,14).astype(int); r=[]
    for k in np.unique(n):
        t=T[n==k]; a,b=np.meshgrid(np.arange(k+1),np.arange(k+1)); m=(a+b)<=k; a,b=a[m]/k,b[m]/k; r.append((t[:,None,0]*(1-a-b)[None,:,None]+t[:,None,1]*a[None,:,None]+t[:,None,2]*b[None,:,None]).reshape(-1,3))
    return np.concatenate(r)
g=dense(P[np.isin(O,[no.index("PP_GARNITURE_BAS"),no.index("PP_ACCOUDOIR")])]); g=g[(g[:,2]>-125.6)&(g[:,2]<-116.8)&(g[:,1]>-12)&(g[:,1]<6)]
for i in mp:
    m=dense(P[O==i],.2); m=m[(m[:,2]>-126)&(m[:,2]<-116.5)&(m[:,1]>-12)&(m[:,1]<4)]
    if not len(m): continue
    qg,eg=K.vers_carte(g)[:2] if i==mp[0] else (qg,eg); qm,em=K.vers_carte(m)[:2]; t=cKDTree(qg); dd,j=t.query(qm,distance_upper_bound=.12); ok=np.isfinite(dd); 
    if not ok.any(): continue
    jeu=np.ravel(em)[ok]-np.ravel(eg)[j[ok]]; k=jeu.argmin(); p=m[ok][k]; 
    print("%-28s jeu mini %.1f mm a y %.2f a %.2f (e echelle %.1f, panneau %.1f)"%(no[i],jeu[k],p[1],p[2],np.ravel(em)[ok][k],np.ravel(eg)[j[ok]][k]))
