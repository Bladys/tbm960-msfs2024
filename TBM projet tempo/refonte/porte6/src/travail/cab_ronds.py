# controle des ronds du plafond : sens des faces, densite, nombre
import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/porte6/src",T+"refonte/avion/src/fuselage"]
import numpy as np, peau as K, pieces6_cabine as C
M=C.pose(C.q_toit(7.25,-184.4))
for n,L in (("bouche",C.bouche(M,1.7)),("anneau",C._anneau_feu(M)),("lentille",C._lentille(M,[(1.27,-.05),(1.15,.035),(0,.055)],"e"))):
    print(n,C.tri(L))
    for m,f in L:
        T_=m.triangles(); P=m.V[T_]; g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); A=np.linalg.norm(g,axis=1); g=g/A[:,None]; d=(g*m.N[T_].mean(1)).sum(1); print("  ",f,len(T_),"facette.normale min %.2f"%d.min(),"facette.cabine %.2f..%.2f"%((g@M[:3,2]).min(),(g@M[:3,2]).max()),"dens",np.round(K.densite(m),2),"|N| %.3f"%np.linalg.norm(m.N,axis=1).min())
