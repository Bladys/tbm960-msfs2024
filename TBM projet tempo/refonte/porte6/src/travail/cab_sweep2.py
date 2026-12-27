import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cab_faux; import numpy as np, peau as K, pieces6_cabine as C
def corde(m):
    m=m.garde("face"); t=m.triangles(); P=m.V[t]; X=np.concatenate([(P[:,i]+P[:,(i+1)%3])/2 for i in range(3)]+[P.mean(1)]); q,e=K.vers_carte(X); i=np.abs(e).argmax(); return np.abs(e).max().round(2),np.percentile(np.abs(e),[50,90,99]).round(2),q[i].round(1)
def nb(m): return m.nb, m.garde("face").nb
h=C.haut(1); p=C.contour_plafond()
for pe in (.5,1.0):
    C.PENTE=pe; C._sta.clear(); print("PENTE",pe,"stations",len(C.stations(h[0])),[len(C.stations(t)) for t in h[1]],"plafond",len(C.stations(p,40)))
    for ma,pas in (((18,90),24),((18,130),24),((18,180),24),((22,130),30)):
        m=C.panneau(*h,pas_mm=pas,maille_mm=ma,garde_mm=0.0,n_arc=1,bord_mm=1.5,retombee_mm=7,bord_trous_mm=0,retombee_trous_mm=0); print(" haut_g",ma,pas,nb(m),corde(m),flush=True)
    for ma,pas in (((24,170),40),((24,240),40),((32,170),40)):
        m=C.panneau(p,(),bord_mm=1.5,retombee_mm=7,garde_mm=0.0,n_arc=1,pas_mm=pas,maille_mm=ma); print(" plafond",ma,pas,nb(m),corde(m),flush=True)
