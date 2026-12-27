"""distord.py [essai|final] : deformation des textures (rapport des deux etirements) par nappe, en surface"""
import numpy as np, sys, json
E=sys.argv[1] if len(sys.argv)>1 else "essai"
Z=np.load("uv_essai.npz" if E=="essai" else "uv.npz"); F=np.load("nappes_essai.npz" if E=="essai" else "nappes_fige.npz"); I=json.loads(bytes(F["info"]).decode()); R=[]
for k,m in enumerate(I):
    if "%d_uv"%k not in Z.files or "CKP_VERRE" in m["fin"]: continue
    u=Z["%d_uv"%k]*4096; q=F["%d_b_q"%k]; v=F["%d_b_v"%k]*25.4; _,r=np.unique(np.round(v*0.001/2e-6).astype(np.int64),axis=0,return_inverse=True); r=r.ravel(); i=0; S=[];A=[]
    for l in Z["%d_src"%k]:
        g=[int(q[l][j]) for j in range(4) if r[q[l][j]]!=r[q[l][j-1]]]; n=len(g); p=v[g]; w=u[i:i+n]; i+=n
        for a,b,c in ((0,1,2),(0,2,3))[:n-2]:
            e1=p[b]-p[a]; L=np.linalg.norm(e1); x=e1/max(L,1e-9); e2=p[c]-p[a]; y=e2-x*(e2@x); H=np.linalg.norm(y); ar=L*H/2
            if ar<1e-3: continue
            M3=np.array([[L,e2@x],[0,H]]); M2=np.array([w[b]-w[a],w[c]-w[a]]).T; s=np.linalg.svd(M2@np.linalg.inv(M3),compute_uv=False); S.append(s); A.append(ar)
    S=np.array(S);A=np.array(A); an=S[:,0]/np.maximum(S[:,1],1e-6); R.append((A[an>1.6].sum()/100,A[an>1.6].sum()/A.sum()*100,m["noeud"],m["ile"],S[:,0].max(),S[:,1].min(),(S[:,0]*S[:,1]*A).sum()**.5/A.sum()**.5))
R.sort(reverse=True); print("cm2 deformes, %, nappe, etirement max, min, moyen (px/mm)"); [print("%7.1f %5.1f%%  %-16s %-18s %.2f %.2f %.2f"%t) for t in R[:22] if t[0]>.05]
