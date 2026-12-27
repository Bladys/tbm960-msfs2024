import numpy as np; m=np.load("maille.npz"); u=lambda x:x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-12)
for c in "GD":
    V,N,F,n,d=[m[c+"_"+k] for k in ("V","N","F","noir","d")]; g=u(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])); k=(g[:,None]*N[F]).sum(2).min(1); D=d[F].min(1); A=m[c+"_A"][F]
    for nom,s in (("libre d>4.5",D>4.5),("repli 1.6-4.5",(D>1.6)&(D<=4.5))):
        s=s&~n; b=s&(k<.85); print(c,nom,int(s.sum()),"sous .85:",int(b.sum()),"sous 0:",int((s&(k<0)).sum()))
        for i in np.flatnonzero(b)[np.argsort(k[b])][:6]: print("   ",round(float(k[i]),2),V[F[i]].mean(0).round(2),"t,j",A[i].mean(0).round(1),"d",round(float(D[i]),1))
print("--- visibles")
Z=np.load("zone.npz"); W=np.concatenate([Z[k] for k in Z.files if k.startswith("CAB|CABINE_MESH") or "PLANCHE" in k]).astype(float)
Y=[(12.6,22.28,-142.5),(16.5,20.5,-131),(-12.6,22.3,-142.5),(12.6,17.5,-130),(5,24,-140)]
for c,sg in (("G",1),("D",-1)):
    V,N,F,n,d=[m[c+"_"+k] for k in ("V","N","F","noir","d")]; X=V[F]; g=u(np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0])); k=(g[:,None]*N[F]).sum(2).min(1); b=np.flatnonzero((k<.8)&~n); O=np.concatenate([W*[sg,1,1],X]); vis=[]
    for i in b:
        p=X[i].mean(0)
        for y in Y:
            y=np.array(y)*[sg,1,1]; D=y-p
            if g[i]@D<=0: continue
            o=p+D/np.linalg.norm(D)*.02; e1=O[:,1]-O[:,0]; e2=O[:,2]-O[:,0]; h=np.cross(D,e2); a=(e1*h).sum(1); a[np.abs(a)<1e-12]=np.nan; s=o-O[:,0]; U=(s*h).sum(1)/a; q=np.cross(s,e1); w=(q@D)/a; t=(e2*q).sum(1)/a
            if not ((U>=0)&(w>=0)&(U+w<=1)&(t>0)&(t<1)).any(): vis.append(i); break
    print(c,"faces a normale ecartee",len(b),"dont visibles",len(vis))
    for i in sorted(vis,key=lambda i:k[i])[:14]: print("  ",round(float(k[i]),2),X[i].mean(0).round(2),"d",d[F[i]].min().round(1),"aire mm2",round(float(np.linalg.norm(np.cross(X[i,1]-X[i,0],X[i,2]-X[i,0]))/2*645),2))
