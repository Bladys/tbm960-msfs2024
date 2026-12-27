import sys,time; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/porte6/src"); import numpy as np, pickle, peau as K, pieces6_porte as M
from collections import Counter
t=time.time(); D=M.mailles(); print(time.time()-t); pickle.dump({n:(m.V,m.N,m.F,m.UV,m.T) for n,(m,d) in D.items()},open(T+"refonte/porte6/src/travail_porte/corr2/mailles1.pkl","wb"))
tot=[0,0]
for n,(m,d) in D.items():
    k=m.triangles() if callable(m.triangles) else m.triangles; k=k if isinstance(k,(int,np.integer)) else len(k); tot[d["os_"]!="PORTE_PILOTE"]+=k
    w=(m.F[:,3]>=0)+1; C={str(x):int(w[np.asarray(m.T)==x].sum()) for x in set(np.asarray(m.T).tolist())}; print(n,d["os_"],k,C)
print(tot)
import sys; sys.exit()
for n,f in dict(fente=lambda:M.poche_fente(M.fente_air()),voy=lambda:M.voyants(M.places_voyants()[:3],None)[0],niche=lambda:M.niche(M.creneau()),fbuse=lambda:M.fond_buse(M.trou_buse(1),M.relief_bas(1)),poche=lambda:M.poche(M.arrondi([(y,a) for a,y in M.POCHE]),58.0,4.0,"a","b",M.relief_bas(1),depouille=4,r_fond=7,pas_mm=18,n=(3,2))).items(): m=f(); print(n,int(((m.F[:,3]>=0)+1).sum()))
