import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/porte6/src",T+"refonte/avion/src/fuselage"]; import numpy as np, peau as K, cotes_fuselage as F
print("EP",F.EP_PEAU*25.4,"JEU",F.JEU*25.4)
c=K.C("porte_pilote"); v=K.verre("porte_pilote"); g=K.C("ceinture_g")
l=np.arange(0,c.longueur_mm,1.); d=g.proche(c.a(l))[1]; k=np.nonzero(np.diff(np.sign(d)))[0]; print("croise ceinture l",l[k],c.p(l[k]).round(2))
lg=np.arange(0,2911,50.); k=K.C("vitre_porte").proche(c.a(lg))[1]; kv=K.verre("vitre_porte").proche(c.a(lg))[1]; print("vers vitre S",np.c_[lg,k,kv].round(0)[:30].tolist())
k=v.proche(c.a(l))[0]; L=v.longueur_mm; k=np.unwrap(k*2*np.pi/L)*L/2/np.pi; print("lv pentes",np.percentile(np.diff(k),[0,1,50,99,100]))
# degagement par station au bord interieur (t -2, h 9)
ls=np.arange(0,2911,40.); P=K.point(c.a(ls)-c.normale(ls)*2/25.4,-9.); R,Tm=K.degagement(P,detail=True); print(np.c_[ls,R,Tm].round(2).tolist())
