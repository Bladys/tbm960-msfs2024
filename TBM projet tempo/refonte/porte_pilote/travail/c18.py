import numpy as np
from PIL import Image
R0="H:/TBM 980/TBM 960/TBM projet tempo/refonte/"; z=np.load(R0+"porte_pilote/travail/haut_uv.npz"); V=z["V"]/.0254; F=z["F"].reshape(-1,3); U=z["uv_UVMap"].reshape(-1,3,2); V=np.stack([V[:,0],V[:,2],-V[:,1]],1); T=V[F]
G=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); G/=np.linalg.norm(G,axis=1)[:,None]; ce=T.mean(1); rng=np.random.default_rng(0)
import json
o=np.array((18.0,16.0,-125.0))          # oeil porte fermee, face a l'arriere
k=np.nonzero((ce[:,2]<-140)&(ce[:,1]>13)&(((o-ce)*G).sum(1)>0))[0]; w=rng.dirichlet((1,1,1),(len(k),300)); P=np.einsum("fnk,fkd->fnd",w,T[k]).reshape(-1,3); Q=np.einsum("fnk,fkd->fnd",w,U[k]).reshape(-1,2)
for n in ("ao","couleur","orm","finition"):
    im=np.asarray(Image.open(R0+"essais/porte_pilote/portes_int_%s.png"%n).convert("RGB")).astype(float); h,l=im.shape[:2]; v=im[np.clip(((1-Q[:,1]%1)*h).astype(int),0,h-1),np.clip((Q[:,0]%1*l).astype(int),0,l-1)]; m=v.min(1) if n!="orm" else v[:,0]
    s=np.nonzero(m<np.median(m)-25)[0]; print(n,"mediane",np.median(m),"sombres",len(s),"/",len(m))
    if len(s):
        g=np.round(P[s]/.6)*.6; u,c=np.unique(g,axis=0,return_counts=True); 
        for i in np.argsort(-c)[:14]: print("   ",u[i].round(1).tolist(),c[i])
print("====")
im=np.asarray(Image.open(R0+"essais/porte_pilote/portes_int_couleur.png").convert("RGB")).astype(float); ao=np.asarray(Image.open(R0+"essais/porte_pilote/portes_int_ao.png").convert("L")).astype(float); h=im.shape[0]
ij=(np.clip(((1-Q[:,1]%1)*h).astype(int),0,h-1),np.clip((Q[:,0]%1*h).astype(int),0,h-1)); tri=np.repeat(k,300)
for c in ((22.2,24.6,-140.4),(22.8,23.4,-141.6),(24.6,14.4,-140.4),(21.6,23.4,-144.6)):
    s=np.nonzero((im[ij].min(1)<150)&(np.linalg.norm(P-np.array(c),axis=1)<.5))[0]
    for t in np.unique(tri[s])[:5]: a=U[t]*h; A2=abs(np.cross(a[1]-a[0],a[2]-a[0]))/2; print(c,"tri",t,"n",(tri[s]==t).sum(),"coul",im[ij][s][tri[s]==t].mean(0).round(),"face",G[t].round(2).tolist(),"aire px",round(A2,1),"aire in2",round(np.linalg.norm(np.cross(T[t][1]-T[t][0],T[t][2]-T[t][0]))/2,3),"ctr",ce[t].round(2).tolist())
