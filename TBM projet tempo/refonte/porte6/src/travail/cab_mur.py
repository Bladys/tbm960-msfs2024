import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src"); import peau as K, numpy as np
MUR_D = np.array([(-246, 20.0), (-240, 20.2), (-235, 20.55), (-217, 21.6), (-208, 21.95), (-195, 21.95), (-172, 22.0), (-150, 22.1)]).T
MUR_G = np.array([(-246, 20.6), (-238, 21.0), (-195.2, 21.85), (-186, 21.95), (-172, 22.2), (-150, 22.4)]).T
for a in (-155,-170,-185,-200,-215,-235):
    print(a,"mur_d",np.interp(a,*MUR_D),"mur_g",np.interp(a,*MUR_G),"S x a y=-15,-10,-5,0,5,9:",np.round(K.point(K.flanc(np.array([-15,-10,-5,0,5,9,12,20,28.]),a,1))[:,0],2))
for n in ("F1","F2","F3","R1","R2","R3","R4"):
    c=K.C(n); P=c.p(np.linspace(0,c.longueur_mm,9)[:-1]); v=K.verre(n); print(n,"S",P.min(0).round(1),P.max(0).round(1),"verre",v.p(np.linspace(0,v.longueur_mm,9)[:-1]).min(0).round(1))
for n in ("cabine_haut_g","cabine_haut_d","cabine_bas_g","cabine_bas_ar_g","cabine_bas_d","plafond_cabine"):
    e,t=K.decoupe(n); print(n,e.longueur_mm,[x.nom for x in t]); 
