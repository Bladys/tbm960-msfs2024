import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cab_faux; import numpy as np, peau as K, pieces6_cabine as C
def corde(m):
    m=m.garde("face"); t=m.triangles(); P=m.V[t]; X=np.concatenate([(P[:,i]+P[:,(i+1)%3])/2 for i in range(3)]+[P.mean(1)]); q,e=K.vers_carte(X); e=np.abs(e); i=np.argsort(-e)[:40]; return e.max().round(2),np.percentile(e,[90,99]).round(2),np.unique(q[i].round(0),axis=0)[:7].tolist()
for c in (1,-1):
    h=C.haut(c)
    for ma,pas in (((18,90),24),((18,70),24),((18,60),20),((15,60),20),((14,75),18)):
        m=C.panneau(*h,pas_mm=pas,maille_mm=ma,garde_mm=0.0,n_arc=1,bord_mm=1.5,retombee_mm=7,bord_trous_mm=0,retombee_trous_mm=0); print(c,ma,pas,m.nb,corde(m),flush=True)
