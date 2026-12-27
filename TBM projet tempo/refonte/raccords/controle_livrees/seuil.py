import os,sys,numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
T="H:/TBM 980/TBM 960/TBM projet tempo/refonte"
sys.path.insert(0,T+"/livree/outils"); import avion as A
NEW=T+"/livree/sortie/Raystudio_N530VX/texture"
L=A.complet(sans=(),modules=A.FUS,garde=lambda m,n,ma,al: al is not None and "ETIQUETTES" not in al and "HUBLOTS" not in al)
c=L.P.mean(1)
box=(c[:,0]>13)&(c[:,0]<31.5)&(c[:,1]>-27)&(c[:,1]<-11)&(c[:,2]>-222)&(c[:,2]<-188)
bary=np.array([[1/3,1/3,1/3],[.6,.2,.2],[.2,.6,.2],[.2,.2,.6]])
cache={}
res={}
for i in np.flatnonzero(box):
    g=L.groupes[L.g[i]]; al=g["alb"]
    if al not in cache:
        p=NEW+"/"+al
        cache[al]=np.asarray(Image.open(p).convert("RGB")) if os.path.exists(p) else None
    a=cache[al]
    if a is None: continue
    n=a.shape[0]; q=bary@L.UV[i]; v=a[(q[:,1]%1*n).astype(int)%n,(q[:,0]%1*n).astype(int)%n]
    k=(g["noeud"],al[7:-9])
    r=res.setdefault(k,[0,0,[]]); r[0]+=1
    if np.median(v.max(1))>135:
        e=np.cross(L.P[i,1]-L.P[i,0],L.P[i,2]-L.P[i,0]); r[1]+=1; r[2].append((*c[i],np.linalg.norm(e)/2))
for k,r in sorted(res.items(),key=lambda k:-k[1][1]):
    if r[1]:
        x=np.array(r[2]); print("%-28s %-22s %6d triangles, %5d clairs, aire %.1f po2  x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f"%(k[0],k[1],r[0],r[1],x[:,3].sum(),x[:,0].min(),x[:,0].max(),x[:,1].min(),x[:,1].max(),x[:,2].min(),x[:,2].max()))
