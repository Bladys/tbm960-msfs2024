# -*- coding: utf-8 -*-
"""Pied de rampe et bord libre de la porte droite sur 3l95vt, comparables au modele : (b, d) sur la levre, puis ecarts en pixels des lignes du modele."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from m_cam2 import *
import numpy as np
from scipy.optimize import least_squares
xch=lambda b:5.95+.75*b/42.25
t=lambda c,b,d,v: pjc(pt3(c,xch(b)-d,v,b,DEG[c]),x)[0]
Z=lambda P,x0,y0,k:[(x0+a/k,y0+b/k) for a,b in P]
pied=Z([(60,60),(135,190),(215,330),(290,415),(400,560),(500,700),(640,900),(790,1110),(950,1330)],150,620,5)
libre=Z([(0,250),(250,560),(500,890),(700,1160),(870,1390)],150,620,5)
crete=Z([(320,0),(420,150),(520,300),(640,470),(760,640),(880,820),(990,1010)],150,620,5)
for nom,Q,v in (("pied",pied,.14),("pied v .20",pied,.20),("bord libre",libre,.0),("bord libre",libre,.085),("arete basse du plateau",crete,.72)):
    print(nom,v)
    for p in Q:
        s=least_squares(lambda z:t(-1,z[0],z[1],v)-np.array(p),[3,.9],diff_step=1e-4); print("   (%.0f,%.0f) b %.2f d %.2f"%(*p,*s.x))
print("modele, porte droite : pied",[tuple(np.round(t(-1,b,d,.14),0)) for b,d in ((1.14,1.06),(3,1.03),(5,.99),(7.95,.93),(13,.89))]," libre peau",[tuple(np.round(t(-1,b,.03,0),0)) for b in (0,3,6,12)]," crete",[tuple(np.round(t(-1,b,d,.72),0)) for b,d in ((1.87,1.47),(5.95,1.45),(12,1.57))])
