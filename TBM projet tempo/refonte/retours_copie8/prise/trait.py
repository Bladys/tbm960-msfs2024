import numpy as np
from PIL import Image
d=np.load("refonte/retours_copie8/porte/neuf.npz"); P,N,T,Ob=d["P"].astype(float),d["N"].astype(float),d["T"],d["O"]; no=d["noms"].astype(str); mt=d["mats"].astype(str)
o=np.array((-9,24,-139.)); t=np.array((21.5,20.8,-127.2)); a=(t-o)/np.linalg.norm(t-o); r=np.cross(a,(0,1.,0)); r/=np.linalg.norm(r); dn=np.cross(a,r); R=np.stack([r,dn,a]); R=R if np.linalg.det(R)>0 else np.stack([-r,dn,a])
G=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])
def tir(x,y):
    v=R.T@np.array(((x-500)/4000,(y-400)/4000,1.)); v/=np.linalg.norm(v); e1=P[:,1]-P[:,0]; e2=P[:,2]-P[:,0]; h=np.cross(v,e2); q=(e1*h).sum(1); q=np.where(abs(q)<1e-12,1e-12,q); s=o-P[:,0]; u=(s*h).sum(1)/q; w=np.cross(s,e1); vv=(w@v)/q; z=(e2*w).sum(1)/q; k=np.flatnonzero((u>=0)&(vv>=0)&(u+vv<=1)&(z>1)); k=k[np.argsort(z[k])][:6]
    return [(no[Ob[i]],mt[T[i]],round(z[i],3),"face" if G[i]@v<0 else "dos",(o+v*z[i]).round(2).tolist()) for i in k]
for x in (100,150,200):
    yl=[]; 
    for y in np.arange(20,200,1.0):
        s=tir(x,y); f=[q for q in s if q[3]=="face"]; yl.append((y,f[0] if f else None,s[0] if s else None))
    b=[(y,f,s) for y,f,s in yl if f is None or f[1]!="z_sable"]; print("x",x,len(b)); [print("  ",q) for q in b[:4]]
