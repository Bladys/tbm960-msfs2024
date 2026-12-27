# occlusion cuite posee sur la surface, vue depuis l'oeil 'coin' : projection simple des texels
import numpy as np, glob
from PIL import Image
R0="H:/TBM 980/TBM 960/TBM projet tempo/refonte/"; z=np.load(R0+"porte_pilote/travail/haut_uv.npz"); V=z["V"]/.0254; F=z["F"].reshape(-1,3); U=z["uv_UVMap"].reshape(-1,3,2); V=np.stack([V[:,0],V[:,2],-V[:,1]],1); print(V.min(0),V.max(0))
ES=R0+"essais/porte_pilote/"; I={n:np.asarray(Image.open(ES+"portes_int_%s.png"%n).convert("RGB")).astype(float) for n in ("ao","couleur","orm")}; print({k:v.shape for k,v in I.items()})
rng=np.random.default_rng(0); w=rng.dirichlet((1,1,1),(len(F),400)); T=V[F]; P=np.einsum("fnk,fkd->fnd",w,T).reshape(-1,3); Q=np.einsum("fnk,fkd->fnd",w,U).reshape(-1,2)
for nom,c in (("sous le repere",(18.75,23.95,-131.0)),("face loin",(19.5,22.4,-129.0)),("bas",(20.9,18.3,-123.6))):
    i=np.linalg.norm(P-np.array(c),axis=1)<.35; 
    for n,im in I.items(): h,l=im.shape[:2]; p=im[np.clip(((1-Q[i,1]%1)*h).astype(int),0,h-1),np.clip((Q[i,0]%1*l).astype(int),0,l-1)]; print(nom,n,i.sum(),"moy",p.mean(0).round(0),"min",p.min(0),"centile5",np.percentile(p,5,0))
h=I["ao"].shape[0]; o=np.array((12.76,21.94,-142.34)); zz=np.array((19.2,23.2,-129.8))-o; zz/=np.linalg.norm(zz); x=np.cross(zz,[0,1,0]); x/=np.linalg.norm(x); y=np.cross(x,zz); D=P-o; t=D@zz; u=D@x/t; v=D@y/t; W=700; a=((u/.36+.5)*W).astype(int); b=((.5-v/.36)*W).astype(int); G=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); vu=np.repeat(((o-T.mean(1))*G).sum(1)>0,400); k=(a>=0)&(a<W)&(b>=0)&(b<W)&vu; val=I["ao"][np.clip(((1-Q[:,1]%1)*h).astype(int),0,h-1),np.clip((Q[:,0]%1*h).astype(int),0,h-1),0]
S=np.full((W,W),0.); Z=np.full((W,W),1e9)
for i in np.nonzero(k)[0][np.argsort(-t[k])]: S[max(b[i]-2,0):b[i]+3,max(a[i]-2,0):a[i]+3]=val[i]
Image.fromarray(S.astype(np.uint8)).save(R0+"porte_pilote/travail/ao_vu.png")
