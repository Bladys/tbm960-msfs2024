"""$PY bavette.py : place libre, pendant l'ouverture, pour une levre noire portee par la porte derriere la levre fixe : derive en t (vers l'entourage) d'un point de la porte au depart de la course"""
import sys,numpy as np; sys.dont_write_bytecode=True; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src"); import peau as K
c=K.C("porte_pilote"); l=np.arange(0,c.longueur_mm,20.)
for t0,h in ((1.0,7.5),):
    P=K.point(c.a(l)+c.normale(l)*(t0/25.4),-h); mx=np.full(len(l),-9.); fin=np.zeros(len(l))
    for x in np.r_[np.arange(0,.03,.001),np.arange(.03,.12,.005)]:
        q,e=K.vers_carte(K.ouvre(P,x)); L,d=c.proche(q); on=(-e<11.5); mx=np.where(on,np.maximum(mx,d-t0),mx); recul=e+h; fin=np.minimum(fin,-recul)
    print("t",t0,"h",h,"derive max vers l'entourage tant que l'on est a moins de 11,5 mm sous S ; rentree max vers la cabine")
    for i in range(0,len(l),8): print("  ".join("%4d:%5.2f/%.2f"%(a,b,f) for a,b,f in zip(l[i:i+8],mx[i:i+8],fin[i:i+8])))
