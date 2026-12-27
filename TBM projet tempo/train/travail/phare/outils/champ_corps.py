# distance de points a la fonderie voisine (champ de distance du module corps), dans Blender : garde du boitier et trajet des fils
import sys
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src"); sys.dont_write_bytecode=True
import numpy as np, math, cotes_train as K, pieces_train_corps as C, pieces_train_phare as P
f=C.champ_corps(); D=lambda q: np.asarray(f(np.atleast_2d(np.asarray(q,float))))
print("PIVOT_T",K.PIVOT_T,"X_TOURILLON",K.X_TOURILLON)
# surface arriere du bras gauche et de l'ame : z le plus en arriere, par (x,y)
for y in (24.5,25.0,25.5,26.0,26.5,27.0,27.5,28.0):
    L=[]
    for x in (1.2,1.5,1.8,2.1,2.4,2.8,3.2,3.6,4.0):
        z=np.linspace(-2.6,2,461); d=D(np.stack([np.full(461,x),np.full(461,y),z],1)); i=np.argmax(d<0); L.append("%6.2f"%z[i] if (d<0).any() else "   -  ")
    print("y %.1f  z arriere pour x=1.2,1.5,1.8,2.1,2.4,2.8,3.2,3.6,4.0 :"%y," ".join(L))
# garde de mes objets
for nom,p in (("corps",P.corps().T(P.MC)),("berceau",P.berceau().T(P.MC)),("collier",P.collier_phare().T(P.MC)),("support",P.support())):
    d=D(p.v); i=d.argmin(); print("%-9s garde minimale sur les sommets %.3f en T %s"%(nom,d[i],np.round(p.v[i],2)))
