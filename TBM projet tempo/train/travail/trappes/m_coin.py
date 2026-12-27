# -*- coding: utf-8 -*-
"""Bord bas du nid d'abeilles et cordon au coin avant des deux portes : intersection des rayons de 3l95vt avec le pan avant, avec le pan bas et avec la levre."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from m_cam2 import *
import numpy as np
from scipy.optimize import least_squares
q=lambda c,u,v,a: pjc(pt3(c,u,v,-45.05-a,DEG[c]),x)[0]
xch=lambda a:5.95+.75*(-45.05-a)/42.25
def sur(c,p,f):
    """(b, u) du point de la surface v = f(b, u) vu au pixel p"""
    s=least_squares(lambda z:q(c,z[1],f(c,z[0],z[1]),-45.05-z[0])-np.array(p),[1.4,4.7],diff_step=1e-4); return s.x,np.linalg.norm(s.fun)
avant=lambda c,b,u:.14+.58*(b-1.14)/(1.835-1.14)
levre=lambda c,b,u:.14
def bas(c,b,u):
    d=xch(-45.05-b)-u; x1=np.interp(b,[1.05,7.95],[1.06,.93]); x2=np.interp(b,[1.85,5.95],[1.47,1.45]); return .14+.58*(d-x1)/(x2-x1)
L=dict(G=dict(bord_nid=[(883,584),(900,593),(916,603),(928,614),(931,626)],ligne_jaune=[(918,606),(918,618),(910,640),(902,676)]))
Z=lambda P,x0,y0,k:[(x0+a/k,y0+b/k) for a,b in P]
L["D"]=dict(bord_nid=Z([(330,115),(255,190),(200,225),(190,250)],90,560,3.2),pied=Z([(200,270),(260,330),(330,440)],90,560,3.2))
print("angles",DEG)
for n,c in (("G",1),("D",-1)):
    for k,P in L[n].items():
        print(n,k)
        for p in P:
            o=[]
            for nom,f in (("pan avant",avant),("pan bas",bas),("levre",levre)):
                (b,u),e=sur(c,p,f); o.append("%s b %.2f, au bord %.2f, v %.2f%s"%(nom,b,xch(-45.05-b)-u,f(c,b,u),"" if e<.5 else " (?%.1f)"%e))
            print("   (%.0f,%.0f) "%tuple(p)," | ".join(o))
    for nom,b,d,v in (("crete modele",1.87,1.47,.72),("pied modele",1.14,1.06,.14)): print("  ",n,nom,np.round(q(c,xch(-45.05-b)-d,v,-45.05-b),1))
