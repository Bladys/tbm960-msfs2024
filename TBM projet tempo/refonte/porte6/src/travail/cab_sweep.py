import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cab_faux; import numpy as np, peau as K, pieces6_cabine as C
def corde(m):
    m=m.garde("face"); t=m.triangles(); P=m.V[t]; X=np.concatenate([(P[:,i]+P[:,(i+1)%3])/2 for i in range(3)]+[P.mean(1)]); e=np.abs(K.vers_carte(X)[1]); return e.max().round(2),np.percentile(e,[50,90,99]).round(2)
def nb(m): return m.nb, m.garde("face").nb
if __name__!="__main__": raise SystemExit
h=C.haut(1); p=C.contour_plafond()
print("perimetre haut_g",round(h[0].longueur_mm),[round(t.longueur_mm) for t in h[1]],[len(t.stations(22)) for t in h[1]],len(h[0].stations(22)),len(h[0].stations(40)))
for ma,pas in (((18,90),22),((24,160),22),((24,160),40),((30,200),40),((36,220),40)):
    m=K.panneau(*h,pas_mm=pas,maille_mm=ma,garde_mm=0.0,n_arc=1,bord_mm=1.5,retombee_mm=7,bord_trous_mm=0,retombee_trous_mm=0); print("haut_g",ma,pas,nb(m),corde(m),flush=True)
for ma,pas in (((24,120),40),((40,250),60),((60,250),60),((60,400),90)):
    m=K.panneau(p,(),bord_mm=1.5,retombee_mm=7,garde_mm=0.0,n_arc=1,pas_mm=pas,maille_mm=ma); print("plafond",ma,pas,nb(m),corde(m),flush=True)
for f in (C.geo_trappe,):
    L=f(1); print("trappe",[(x.nb,a) for x,a in L]); t=C.trappe(1); print(len(t.stations(22)),t.longueur_mm)
L=C.geo_joints(); print("joints",[(x.nb,a) for x,a in L]); print("issue",[x.nb for x,a in C.geo_issue()],[x.nb for x,a in C.geo_issue_cuir("c")]); print("lum",[x.nb for x,a in C.geo_lumieres()]); print("hublot",{h:[x.nb for x,a in C.geo_hublot(h)] for h in ("F1","F2")},[x.nb for x,a in C.geo_pave("F2")[0]],[x.nb for x,a in C.geo_vitre("F2")])
