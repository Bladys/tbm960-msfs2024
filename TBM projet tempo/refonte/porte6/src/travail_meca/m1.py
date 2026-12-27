import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src"); import numpy as np, peau as K
c=K.C("porte_pilote"); v=K.verre("porte_pilote"); print(type(v), c.longueur_mm, v.longueur_mm, K.AXES)
l=np.arange(0,c.longueur_mm,100.); q=c.a(l); w=c.normale(l); P=c.p(l); D=K.epaisseur(q); lv,dv=v.proche(q); 
f=np.linalg.norm(K.exterieur(q)-P,axis=1)*25.4
for i in range(len(l)): print("%5.0f  x%6.2f y%6.2f a%7.2f  n(y%5.2f a%5.2f) ep%6.1f face%6.1f  dist verre %6.1f"%(l[i],*P[i],w[i,0],w[i,1],D[i],f[i],dv[i]))
