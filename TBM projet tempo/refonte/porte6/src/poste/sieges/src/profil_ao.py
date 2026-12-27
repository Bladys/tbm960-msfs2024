import sys, time; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import sans_blender, numpy as np
import occlusion as O, construire as K
from noyau import raster
K.finitions(); t0=time.time(); S=O.triangles(K.siege()+K.rails()); print("triangles",S.shape,round(time.time()-t0,1)); sol=O.rect((-1500,-396.6,-1500),(3000,0,0),(0,0,3000)); TRI=np.concatenate([S,sol])
T=O.T; P,N,g=(np.load(T+"peint_%s.npy"%k,mmap_mode="r") for k in ("P","N","g")); G=np.asarray(g); print({int(i):int((G==i).sum()) for i in np.unique(G)})
y,x=np.nonzero(G==1); p,n=np.asarray(P[y,x],np.float32),np.asarray(N[y,x],np.float32)/127
for d in O.fibonacci(12)[3:6]:
    t=time.time(); c=n@d.astype(np.float32); k=np.nonzero(c>.02)[0]; a=np.cross(d,(0,1,0)); a/=np.linalg.norm(a); b=np.cross(d,a); B=np.stack([a,b,d],1).astype(np.float32); q=p[k]@B; t1=time.time(); lo,hi=q[:,:2].min(0)-1,q[:,:2].max(0)+1; res=float((hi-lo).max())/760; W,H=np.ceil((hi-lo)/res).astype(int)+1; tt=TRI@B; m=(tt[...,:2].max(1)>lo).all(1)&(tt[...,:2].min(1)<hi).all(1); tt=tt[m]; pp=(tt[...,:2]-lo)/res; t2=time.time(); f=raster(pp.reshape(-1,2),np.arange(len(pp)*3).reshape(-1,3),H,W); t3=time.time(); z=np.full(H*W,-1e9,np.float32); pix,tr,b1,b2=f; zz=(tt[tr,0,2]*(1-b1-b2)+tt[tr,1,2]*b1+tt[tr,2,2]*b2).astype(np.float32); np.maximum.at(z,pix,zz); t4=time.time(); print("points",len(k),"res",round(res,2),"tris",len(tt),"frag",len(pix),"| proj %.2f prep %.2f raster %.2f zbuf %.2f"%(t1-t,t2-t1,t3-t2,t4-t3))
