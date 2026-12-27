import sys; sys.path[:0]=["outils","../socle"]; import degage as G, numpy as np
V,K,N,M=[],[],[],[]
for f in ("TBM960_COCKPIT_LOD0.gltf","TBM960_FUSELAGE_LOD0.gltf"): v,k,n,m=G.triangles(f); g=(v[...,2].max(1)>-160)&(v[...,2].min(1)<-100)&(v[...,0].max(1)>14); V.append(v[g]); K.append(k[g]+len(N)); N+=n; M+=m
V=np.vstack(V); K=np.concatenate(K); o=np.array([12.6,22.3,-142.5]); v=np.array([27,21,-131.]); a=v-o; a/=np.linalg.norm(a); d=np.cross(a,[0,1.,0]); d/=np.linalg.norm(d); h=np.cross(d,a); W,H=960,540; f=H/2/.62
e1,e2=V[:,1]-V[:,0],V[:,2]-V[:,0]; nn=np.cross(e1,e2)
def rayon(px,py):
    r=a+d*(px-W/2)/f+h*(H/2-py)/f; r/=np.linalg.norm(r); p=np.cross(r,e2); D=(e1*p).sum(1); ok=np.abs(D)>1e-9; F=np.where(ok,1/np.where(ok,D,1),0); s=o-V[:,0]; u=F*(s*p).sum(1); q=np.cross(s,e1); w=F*(q@r); t=F*(e2*q).sum(1); g=ok&(u>=0)&(w>=0)&(u+w<=1)&(t>.4)&((nn@r)<0); i=np.nonzero(g)[0]; i=i[np.argsort(t[i])][:4]; return [(N[K[k]][:18]+"/"+M[K[k]][-12:],round(float(t[k]),2),(o+r*t[k]).round(1).tolist()) for k in i]
for px in (20,80,140,170,540,600,660):
    for py in (40,120,208,300,420,500):
        R=rayon(px,py)
        print(px,py,R[:3])
