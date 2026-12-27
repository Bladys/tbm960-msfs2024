import sys, numpy as np
sys.path[:0]=["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"]
import pieces_train_trappes as M, cotes_train as K
from peau_ventre import y_peau
for c in (1,-1):
    p=M.porte(c); I=np.linalg.inv(M.ouvre(c)); D=np.array([K._pt(I,q) for q in p.nid]); v=np.array([q[1]-y_peau(q[0],q[2]) for q in D])
    b=-45.05-D[:,2]; i=v.argmin(); print("NID c=%+d  %d points, hauteur au-dessus de la peau %.3f a %.3f ; mini a b %.2f ; ame blanche au-dessus de la peau noire .085"%(c,len(D),v.min(),v.max(),b[i]))
    for b0 in (1.2,1.3,1.4,1.5,1.6,1.7,1.8):
        k=(b>=b0)&(b<b0+.1)
        if k.any(): print("NID    b %.1f : v %.3f a %.3f"%(b0,v[k].min(),v[k].max()))
