import numpy as np, json; T="H:/TBM 980/TBM 960/TBM projet tempo/"; d=np.load(T+"refonte/porte6/src/poste/coque/final_neuf.npz"); I=json.loads(str(d["info"]))
for k,o in enumerate(I):
    if o["nom"]=="COQ_CASQUETTE": print(k,o["mats"],o["fin"]); K=k
k=K; co=d["%d_co"%k]/.0254; P=np.c_[co[:,0],co[:,2],-co[:,1]]; vi=d["%d_vi"%k]; ls,lt=d["%d_ls"%k],d["%d_lt"%k]; mi=d["%d_mi"%k]; f=d["%d_f"%k]; print("faces",len(ls),"cotes",np.unique(lt,return_counts=True),"mat",np.unique(mi,return_counts=True),"fin",np.unique(f,return_counts=True)); uv=d["%d_uv"%k]*4096
L=[];Q=[]
for a,b,m in zip(ls,lt,mi):
    for i in range(1,b-1): L.append((a,a+i,a+i+1)); Q.append(m)
L=np.array(L);Q=np.array(Q); X=P[vi[L]]*25.4; U=uv[L]; e1,e2=X[:,1]-X[:,0],X[:,2]-X[:,0]; d1,d2=U[:,1]-U[:,0],U[:,2]-U[:,0]
n=np.cross(e1,e2); A=np.linalg.norm(n,axis=1)/2; n/=2*A[:,None]+1e-12; t=e1/(np.linalg.norm(e1,axis=1)[:,None]+1e-12); b=np.cross(n,t); M=np.stack([np.stack([(e1*t).sum(1),(e2*t).sum(1)],1),np.stack([(e1*b).sum(1),(e2*b).sum(1)],1)],1); W=np.stack([d1,d2],2); ok=A>.02; J=W[ok]@np.linalg.inv(M[ok]); s=np.linalg.svd(J,compute_uv=False); c=X[ok].mean(1)/25.4; q=Q[ok]; A=A[ok]
print(o and [m for m in I[k]["mats"]])
for m in np.unique(q):
    for lo,hi in((0,5),(5,10),(10,14),(14,17),(17,19),(19,21),(21,25)):
        for sg in(1,-1):
            g=(q==m)&(c[:,0]*sg>=lo)&(c[:,0]*sg<hi)
            if g.sum()>3: w=A[g]/A[g].sum(); print(m,"x",sg*lo,sg*hi,"tri",g.sum(),"smax moy %.2f smin moy %.2f ; pire aniso %.1f"%((s[g,0]*w).sum(),(s[g,1]*w).sum(),(s[g,0]/np.maximum(s[g,1],1e-6)).max()))
np.savez("casq_avant.npz",T=P[vi[L]].astype(np.float32),N=d["%d_no"%k][L][:,:,[0,2,1]]*[1,1,-1],U=d["%d_uv"%k][L]*[1,-1]+[0,1],F=(np.array([I[k]["mats"][m]!="CKP_COQUE__CUIR" for m in Q])*2).astype(int),fin=np.repeat(f,lt-2))
