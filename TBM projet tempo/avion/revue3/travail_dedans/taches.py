import numpy as np,sys,glob,os
from PIL import Image
D=sys.argv[1]; sc=np.load(D+"/scene.npz"); noms=list(sc["noms"]); TO=sc["TO"]; S=sc["S"].astype(float); T=sc["T"]; UV=sc["UV"]
A,B,C=(S[T[:,i]] for i in range(3))
im=np.asarray(Image.open(D+"/../projet/texture/TBM960_CABINE_COMP.png"))[:,:,0].astype(float); h,w=im.shape
def ao(ff,PP):
    a,e1,e2=A[ff],B[ff]-A[ff],C[ff]-A[ff]; v=PP-a; d11=(e1*e1).sum(1); d12=(e1*e2).sum(1); d22=(e2*e2).sum(1); p1=(v*e1).sum(1); p2=(v*e2).sum(1); de=np.maximum(d11*d22-d12*d12,1e-12); b1=(d22*p1-d12*p2)/de; b2=(d11*p2-d12*p1)/de; u=UV[ff]; uv=u[:,0]*(1-b1-b2)[:,None]+u[:,1]*b1[:,None]+u[:,2]*b2[:,None]; return im[np.clip(((1-uv[:,1])%1*h).astype(int),0,h-1),np.clip((uv[:,0]%1*w).astype(int),0,w-1)]
acc={}
for f in sorted(glob.glob(D+"/ray_*.npz")):
    r=np.load(f)
    if not {"F1","F2","P1","P2"}<=set(r.files): print(os.path.basename(f),r.files); continue
    F1,F2=r["F1"].ravel(),r["F2"].ravel(); P1,P2=r["P1"].reshape(-1,3),r["P2"].reshape(-1,3)
    m=(F1!=F2)&(F1>=0)&(F2>=0); m[m]&=TO[F1[m]]==TO[F2[m]]; dist=np.linalg.norm(P1-P2,axis=1); m&=dist<.6
    if not m.any(): continue
    a=ao(F2[m],P2[m])
    for o in np.unique(TO[F2[m]]):
        q=TO[F2[m]]==o; P=P2[m][q]; acc.setdefault(noms[o],[]).append((os.path.basename(f)[4:-4],q.sum(),np.median(dist[m][q]),np.median(a[q]),P.min(0),P.max(0)))
for n,L in sorted(acc.items(),key=lambda t:-sum(x[1] for x in t[1]))[:28]:
    mn=np.min([x[4] for x in L],0); mx=np.max([x[5] for x in L],0); print("%-34s %5d rayons recul %.2f ombre peinte %3.0f  x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f  %s"%(n,sum(x[1] for x in L),np.median([x[2] for x in L]),np.median([x[3] for x in L]),mn[0],mx[0],mn[1],mx[1],mn[2],mx[2],",".join(x[0] for x in L)))
