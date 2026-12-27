# collerette refaite par l'equipe poste (132 points) : facettes, et place par rapport a l'ancienne et a la coupe
import sys,json,numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/porte6/src"]; import peau as K
def lis(f,n):
    Z=np.load(f,allow_pickle=True)
    if "meta" in Z: P=Z["P"]; me=json.loads(str(Z["meta"])); return np.concatenate([P[p["deb"]:p["deb"]+p["n"]] for p in me if p["noeud"]==n])/.0254
    print({k:Z[k].shape for k in Z.files}); print(str(Z["K"])[:300] if "K" in Z else ""); return None
for t,f in (("ancienne","src/travail/cab_montage/avant.npz"),("neuve","src/poste/sieges/neuf.npz")):
    X=lis(T+"refonte/porte6/"+f,"SIE_023_02")
    if X is None: continue
    V=X.reshape(-1,3); u,i=np.unique(np.round(V,4),axis=0,return_inverse=True); q,e=K.vers_carte(u); g=(q[:,1]>-155.5)&(e>-1); l,d=K.C("masque_g").proche(q[g]); L=K.C("masque_g").longueur_mm
    b=(l/L*48).astype(int); m=[d[b==k].max() for k in range(48) if (b==k).any()]; print(t,len(X),"tri, sommets",len(u)," bord exterieur au-dela de la coupe : min %.1f max %.1f mm"%(min(m),max(m)))
    T_=i.reshape(-1,3); E=np.sort(np.concatenate([T_[:,[0,1]],T_[:,[1,2]],T_[:,[2,0]]]),1); 
    # silhouette : points au plus loin du centre par angle
    c=q[g].mean(0); a=np.arctan2(*(q[g]-c).T); r=np.hypot(*(q[g]-c).T); j=[ np.flatnonzero(np.abs((a-t0+np.pi)%(2*np.pi)-np.pi)<.02) for t0 in np.unique(np.round(a,2))]; k=np.unique([z[np.argmax(r[z])] for z in j if len(z)]); k=k[np.argsort(a[k])]; W=u[g][k]; print("   points du bord",len(k)); s=np.roll(W,-1,0)-W; s=s[np.linalg.norm(s,axis=1)>.03]; s/=np.linalg.norm(s,axis=1)[:,None]; an=np.degrees(np.arccos(np.clip((s*np.roll(s,-1,0)).sum(1),-1,1))); print("   angles : median %.1f p95 %.1f max %.1f"%(np.median(an),np.percentile(an,95),an.max()))
