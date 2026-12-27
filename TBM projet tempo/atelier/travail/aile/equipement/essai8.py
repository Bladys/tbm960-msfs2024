from calage6 import *
import cotes_aile as G
from cotes_aile import PEAU, uv
# cylindre du radome prolongé : demi-largeur ou il sort de l'extrados, comparee a l'empreinte officielle
E=[(5.45,-135.35),(4.30,-135.82),(3.72,-136.5),(3.14,-137.6),(2.55,-139.0),(2.00,-140.5),(1.55,-141.8),(1.22,-142.55),(.72,-142.98)]
for R in (5.93,5.98,6.05):
    out=[]
    for a in (-135.5,-136.5,-137.6,-139.0,-140.5,-141.8,-142.55,-143,-143.5):
        r=[]
        for sg in (1,-1):
            s=np.linspace(0,5.9,600); x=178+sg*s; P=PEAU.point(uv(x,np.full(600,a),"h")); L=LOC(P) if 'LOC' in globals() else np.stack([(P-OR)@EX,(P-OR)@EY,(P-OR)@UR],-1); d=np.hypot(L[:,0],L[:,1])-R; i=np.nonzero(d<0)[0]
            r.append(s[i[-1]] if len(i) else -1)
        out.append("%.1f: %.2f/%.2f"%(a,*r))
    print("R",R," | ".join(out))
print("crete du cylindre : y a x=178"); 
for a in (-129.5,-133,-137,-140,-143,-144): z=(a-OR[2]); print(a, "cyl %.2f"%((OR+UR*z/UR[2]+EY*5.93)[1]), "peau %.2f"%float(PEAU.point(uv(178.0,a,"h"))[0,1]), end=" ; ")
