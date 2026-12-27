import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cab_faux; import numpy as np, peau as K, pieces6_cabine as C
def corde(m):
    m=m.garde("face"); t=m.triangles(); P=m.V[t]; X=np.concatenate([(P[:,i]+P[:,(i+1)%3])/2 for i in range(3)]+[P.mean(1)]); q,e=K.vers_carte(X); i=np.argsort(-np.abs(e))[:3]; return m.nb,np.abs(e).max().round(3),np.percentile(np.abs(e),[50,90,99]).round(3),[(q[k].round(1).tolist(),float(e[k].round(2)),round(float(np.linalg.norm(P[k%len(P)][0]-P[k%len(P)][1])*25.4))) for k in i]
ext,tr=C.haut(-1)
for ma,pas in (((46,95),22),((30,95),22),((24,110),22),((20,120),22),((18,90),18)):
    m=K.panneau(ext,tr,bord_mm=1.5,retombee_mm=7,garde_mm=0,n_arc=1,bord_trous_mm=0,retombee_trous_mm=0,pas_mm=pas,maille_mm=ma); print(ma,pas,"total",m.nb,corde(m),flush=True)
