import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/porte6/src"); import numpy as np, peau as K, pieces6_porte as M
R=K._rangs
def rg(*a,**k): r=R(*a,**k); print("  rangs",len(r[0]),a[:4]); return r
K._rangs=rg
S=M.stations_
def st(c,p): r=S(c,p); print("  stations",len(r),"long",round(c.longueur_mm),"pas",p); return r
M.stations_=st
P=M.panneau_
def pa(*a,**k): m=P(*a,**k); print("panneau",int(((m.F[:,3]>=0)+1).sum()),{t:int((((m.F[:,3]>=0)+1)*(np.asarray(m.T)==t)).sum()) for t in set(np.asarray(m.T).tolist())}); return m
M.panneau_=pa
M.garniture_bas(); M.bas_g(); M.haut(1); M.bas_d()
