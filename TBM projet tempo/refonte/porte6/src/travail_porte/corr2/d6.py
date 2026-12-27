import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/porte6/src"); import numpy as np, peau as K, pieces6_porte as M
P=M.panneau_; B=M.relief_bas(1)
from collections import Counter
for ma,t,g in (((11.,34.),.6,13.),((14.,40.),.7,14.),((16.,45.),.7,14.)):
    def pa(*a,**k):
        k.update(maille_mm=ma,tol_mm=t,tol_deg=g); m=P(*a,**k)
        # ecart vrai : milieux des triangles et des aretes
        f=m.triangles(); c=m.V[f].mean(1); q,e=K.vers_carte(c); d=np.abs(e-B(q)); ok=(e>-1.5); n=np.cross(m.V[f[:,1]]-m.V[f[:,0]],m.V[f[:,2]]-m.V[f[:,0]]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-15; an=np.degrees(np.arccos(np.clip((n[:,None]*m.N[f]).sum(2).min(1),-1,1)))
        print(ma,t,g,len(f),"ecart mm centiles 95/99/max",np.percentile(d[ok],[95,99,100]).round(2),"angle face/normale 95/99/max",np.percentile(an[ok],[95,99,100]).round(1)); return m
    M.panneau_=pa; M.garniture_bas()
