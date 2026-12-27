import sys
from unittest.mock import MagicMock
for m in ("bpy","bmesh","mathutils","mathutils.bvhtree","mathutils.kdtree","mathutils.geometry"): sys.modules.setdefault(m, MagicMock())
sys.path.insert(0,"src")
import numpy as np, cotes_train as K, peau_ventre as PV
D=np.load("sortie/env6.npz"); Q=D["DIR_BIELLE"]
E=[("s",k) for k in np.r_[np.linspace(1,.1,37),np.linspace(.1,0,21)]]+[("det",0),("com",0)]+[("b",b) for b in range(-28,29,2)]+[("cb",b) for b in range(-28,29,4)]
A=np.array(K.BIELLE_DIR_AV)
for i,(g,b) in enumerate(E):
    if g!="b" or b%4: continue
    q=Q[i]; y=np.array([PV.y_peau(abs(x),a) for x,_,a in q]); jeu=q[:,1]-y; k=jeu.argmin(); M=K.etat(1,None,b,0)["BIELLE_DIRECTION"]; a1=(M@np.r_[A,1])[:3]
    print("braquage %+d : axe avant %s ; point le plus proche de la peau exterieure %s, jeu %.2f ; sous l'axe %.2f ; ecart en plan %s"%(b,a1.round(2),q[k].round(2),jeu[k],a1[1]-q[k][1],(q[k]-a1)[[0,2]].round(2)))
