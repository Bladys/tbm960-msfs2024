import sys,numpy as np; sys.path.insert(0,"refonte/avion/src"); import gltf_np as G
P="cockpit_d/integration/final/projet/model/TBM960_COCKPIT_LOD0.gltf"; M=G.Modele(P); o=np.array([.1,.62,-3.55]); c=np.array([-.60,.03,-3.35])
f=c-o; f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); h=np.cross(r,f)
for n,k,mat,X,I in M.morceaux():
    if n!="COCKPIT_COQUE" or mat["name"]!="CKP_COQUE": continue
    u,inv=np.unique(X.round(5),axis=0,return_inverse=True); inv=inv.ravel(); F=inv[I]; p=np.arange(len(u))
    def rac(a):
        while p[a]!=a: p[a]=p[p[a]]; a=p[a]
        return a
    for t in F:
        a=rac(t[0])
        for b in t[1:]: p[rac(b)]=a
    R=np.array([rac(a) for a in range(len(u))]); c_=R[F[:,0]]
    q=(X[I].mean(1)-o); z=q@f; x=(q@r)/z/.05; y=(q@h)/z/.05
    g=(z>0)&(abs(x)<2.6)&(abs(y)<1)&(X[I].mean(1)[:,0]<-.4)
    for k_ in np.unique(c_[g]):
        m=c_==k_; V=u[np.unique(F[m])]; print("comp",k_,"tri",m.sum(),V.min(0).round(3),V.max(0).round(3), "H",(V.min(0)/.0254).round(2),(V.max(0)/.0254).round(2))
