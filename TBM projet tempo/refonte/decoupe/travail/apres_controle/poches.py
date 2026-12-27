import sys; D="H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe"; sys.path.insert(0,D); sys.dont_write_bytecode=True
import numpy as np, time, yeux as Y
from yeux import *
R_=modele(REF); r=Scene(R_); m=absentes(r,Scene(modele(os.path.join(A,"projet","model")))); aire=np.linalg.norm(r.N,axis=1)/2; reste=m.copy(); vu=np.zeros(len(m),int)
for e in ("ouvert","ferme","a25"):
    t0=time.time(); S,k,t=vues(R_,ETATS[e],reste); vu=np.maximum(vu,k); reste&=(k>=0)&(k<5); print(e,"vues>=5",(k>=5).sum(),"%.0f cm2"%(aire[k>=5].sum()*1e4),"vues>=1",(k>=1).sum(),"restent",reste.sum(),t.splitlines()[-1],"%.0f s"%(time.time()-t0),flush=True)
np.savez("poches.npz",vu=vu,m=m)
