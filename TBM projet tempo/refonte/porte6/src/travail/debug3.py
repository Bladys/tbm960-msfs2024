import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src"); import numpy as np, peau as K
ext,tr=K.decoupe("plafond_poste"); m=K.panneau(ext,tr,maille_mm=(50,100),pas_mm=30,n_arc=2,bord_mm=1.2,garde_mm=.8,tendre=False)
F=m.F; E=[];W=[]
for i,f in enumerate(F.tolist()):
    f=[x for x in f if x>=0]
    for a,b in zip(f,f[1:]+f[:1]): E.append((min(a,b),max(a,b)));W.append(i)
u,inv,c=np.unique(np.array(E),axis=0,return_inverse=True,return_counts=True); inv=inv.ravel(); print("numpy",np.__version__,"aretes",(c>2).sum())
for k in np.flatnonzero(c>2)[:6]:
    fs=[W[j] for j in np.flatnonzero(inv==k)]; print("D",u[k],[(F[f].tolist(),m.T[f]) for f in fs],np.round(K.vers_carte(m.V[u[k]])[0],4).tolist())
    for f in fs: print("D   ",np.round(K.vers_carte(m.V[[x for x in F[f] if x>=0]])[0],4).tolist())
