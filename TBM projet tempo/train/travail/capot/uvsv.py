# uvsv.py <u.npz> NOM[,NOM] [seuil] : faces dont le depliage est etire (valeurs singulieres du passage 3D -> texture, px/in)
import sys, numpy as np
Z=np.load(sys.argv[1]); seuil=float(sys.argv[3]) if len(sys.argv)>3 else 16
for n in sys.argv[2].split(","):
    U=Z["u_"+n]*4096; P=Z["p_"+n].astype(float); e1=P[:,1]-P[:,0]; e2=P[:,2]-P[:,0]; N=np.cross(e1,e2); a=np.linalg.norm(N,axis=1)/2; ok=np.where(a>.004)[0]; S=np.zeros((len(P),2)); M=Z["n_"+n]; m=Z["m_"+n]
    for i in ok:
        x=e1[i]/np.linalg.norm(e1[i]); y=np.cross(N[i],x); y/=np.linalg.norm(y); A=np.array([[e1[i]@x,e2[i]@x],[e1[i]@y,e2[i]@y]]); B=np.array([U[i,1]-U[i,0],U[i,2]-U[i,0]]).T; S[i]=np.linalg.svd(B@np.linalg.inv(A),compute_uv=False)
    alt=np.where(ok,1,1); h=np.array([a[i]/max(np.linalg.norm(e1[i]),np.linalg.norm(e2[i]),np.linalg.norm(e2[i]-e1[i]))*2 for i in range(len(P))]); q=np.array([i for i in ok if S[i,1]<seuil and h[i]>.03 and M[m[i]]=="capot_ext"],int); q=q[np.argsort(-a[q])] if len(q) else q
    print(n,"faces etirees",len(q),"aire %.2f in2 sur %.0f"%(a[q].sum(),a.sum()))
    for i in q[:10]: print("   aire %.2f sv %s n %s c %s"%(a[i],S[i].round(1).tolist(),(N[i]/np.linalg.norm(N[i])).round(2).tolist(),P[i].mean(0).round(2).tolist()))
