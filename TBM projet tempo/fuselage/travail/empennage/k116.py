# k116.py : a du bord noir -> clair (ou clair -> noir) cherche dans une fenetre, pour une suite d'abscisses, vues g06 et g26 (photo et rendu) ; k116.py a0 a1 sens x1 x2 ...
import sys, numpy as np
from k114 import *
a0,a1,sens=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3])
for x in (float(t) for t in sys.argv[4:]):
    o=[]
    for s in (1,-1):
        for n in SRC:
            d0=E.ba_plan(abs(x)); a=np.arange(d0-a0,d0-a1,-.05); f=np.mean([bil(I[n],*(pr(n,surf(s*(x+d),a+E.ba_plan(x+d)-d0)).T)) for d in np.linspace(-1.2,1.2,7)],0); g=rendu(n,pr(n,surf(s*x,a)))
            for q in (f,g):
                if q is None: o.append("  -  "); continue
                k=np.gradient(q)*sens; i=np.argmax(k); o.append("%5.2f"%(d0-a[i]))
    print("x %5.1f | gauche g06 photo %s rendu %s g26 photo %s rendu %s | droite g06 photo %s rendu %s g26 photo %s rendu %s   (distance au bord d'attaque, in)"%((x,)+tuple(o)))
