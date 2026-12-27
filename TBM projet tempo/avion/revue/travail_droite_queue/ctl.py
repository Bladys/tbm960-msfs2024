import sys, time; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_droite_queue")
from ras import *
from scipy.spatial import cKDTree
M=Modele().geo(); V,F=M.V,M.F; e1,e2=V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]; G=np.cross(e1,e2); ar=np.linalg.norm(G,axis=1)/2; G/=np.maximum(2*ar,1e-12)[:,None]; C=V[F].mean(1)
# 1. etiquettes a l'envers (en miroir)
u=M.UV[F]; d1,d2=u[:,1]-u[:,0],u[:,2]-u[:,0]; det=d1[:,0]*(-d2[:,1])-(-d1[:,1])*d2[:,0]
for nm in ("TBM960_ETIQUETTES","Registration_Number"):
    j=list(M.mats).index(nm); k=(M.ma==j)&(ar>1e-6); print(nm,"triangles",k.sum(),"en miroir",(det[k]<0).sum(), sorted(set(M.nds[M.nd[k&(det<0)]]))[:20])
    m=k&(det<0)
    if m.any():
        c=C[m]; print(np.round(c[:: max(1,len(c)//12)],1).tolist())
# 2. faces confondues (scintillement) : points au centre des triangles exterieurs, autre triangle dans le meme plan
ext=(ar>.02)&(C[:,2]<-250); ids=np.nonzero(ext)[0]; tr=cKDTree(C[ids]); 
# echantillon : centres + milieux ; recherche d'un triangle proche contenant le point
from collections import Counter
cnt=Counter(); ex={}
P=C[ids]; near=tr.query(P,k=24)[1]
A=V[F[ids]]
for q in range(1,24):
    t=ids[near[:,q]]; s=ids; same=(M.nd[t]==M.nd[s]); n=G[t]; dist=np.abs(((P-V[F[t,0]])*n).sum(1)); par=np.abs((G[s]*n).sum(1))>.995; ok=(dist<.0015)&par
    # point dans le triangle t
    a,b,c=V[F[t,0]],V[F[t,1]],V[F[t,2]]; v0,v1,v2=b-a,c-a,P-a; d00,d01,d11=(v0*v0).sum(1),(v0*v1).sum(1),(v1*v1).sum(1); d20,d21=(v2*v0).sum(1),(v2*v1).sum(1); de=d00*d11-d01*d01; de=np.where(np.abs(de)<1e-14,1,de); v=(d11*d20-d01*d21)/de; w=(d00*d21-d01*d20)/de; ok&=(v>1e-3)&(w>1e-3)&(v+w<.999)
    # pas de sommet commun
    sh=(F[s][:,:,None]==F[t][:,None,:]).any((1,2)); ok&=~sh
    for i in np.nonzero(ok)[0]:
        key=(M.nds[M.nd[s[i]]],M.mats[M.ma[s[i]]][7:],M.nds[M.nd[t[i]]],M.mats[M.ma[t[i]]][7:],bool((G[s[i]]@G[t[i]])>0)); cnt[key]+=1; ex.setdefault(key,[]).append((round(ar[s[i]],2),np.round(P[i],1).tolist(),float(round(dist[i],4))))
for k,n in cnt.most_common(30): print(n,k,sorted(ex[k],key=lambda z:-z[0])[:4])
