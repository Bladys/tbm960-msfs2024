import numpy as np, sys, math, time; from PIL import Image; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
exec(open(sys.argv[1],encoding="utf-8").read()); Z=np.load(sys.argv[2]); cote=int(sys.argv[4]); k=np.array([str(m)=="TBM960_EMPENNAGE" for m in Z["mats"]])[Z["M"]]; P,U,K=Z["P"][k],Z["U"][k],Z["K"][k]; C=np.asarray(Image.open(sys.argv[3]).convert("RGB")).astype(int)
_,v=np.unique(np.round(U.reshape(-1,2)*1e6).astype(np.int64),axis=0,return_inverse=True); v=v.reshape(-1,3); n=v.max()+1; _,g=connected_components(coo_matrix((np.ones(2*len(v)),(np.r_[v[:,0],v[:,1]],np.r_[v[:,1],v[:,2]])),(n,n))); il=g[v[:,0]]; _,il=np.unique(il,return_inverse=True)
s=22.6*cote/ (2048 if cote==2048 else 4096); T=U*2048/11.1; I=[]; cl={}
S=C.shape[0]
for i in range(il.max()+1):
    t=T[il==i]; ar=np.abs((t[:,1,0]-t[:,0,0])*(t[:,2,1]-t[:,0,1])-(t[:,1,1]-t[:,0,1])*(t[:,2,0]-t[:,0,0])); _,j=np.unique(np.round(t.mean(1),4),axis=0,return_index=True); c=U[il==i].mean(1)[ar.argmax()]; q=C[min(S-1,int((1-c[1])*S)),min(S-1,int(c[0]*S))]; cl[i]=str((q//24).tolist()); I.append(t[j])
from collections import Counter; print(len(I),Counter(cl.values()).most_common(12))
t0=time.time(); e,b=range_image(I,4/cote,cl=cl if len(sys.argv)>5 else None); print("ech %.5f -> %.2f px/in a 4096, %.0f s"%(e,e*4096,time.time()-t0))
