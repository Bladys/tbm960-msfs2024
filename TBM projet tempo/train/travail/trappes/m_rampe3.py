# -*- coding: utf-8 -*-
"""Porte du TBM 900 (z1ljcq) : largeur de la levre et de la rampe du bord libre, avec la camera calee de m_porte900b."""
import numpy as np
from m_porte900b import *
ARETE=[(1200,430),(1100,447),(1050,457),(950,479),(890,487),(800,487),(750,500),(700,511),(650,525)]
PIED=[(1200,443),(1100,461),(1050,469),(950,491),(880,499),(800,513),(740,522),(660,536)]
for pav,a0,f0,u0 in ((1.06,-90,450,8),(None,-90,450,8)):
    lo=np.array([-125,-12,.5,-1.2,-1.4,-3.2,250,-.4,-88,.6,-84,.7,-79,.7,-74,-72,.2,.1,-88,.6]); hi=np.array([-70,16,16,1.2,1.2,3.2,3000,.4,-80,1.7,-74,1.9,-64,1.6,-58,-54,.8,.6,-82,1.6]); S=[]
    for a0,f0,u0 in itertools.product((-90,-98),(450,900),(0,8)):
        x0=np.array([a0,u0,7,-.3,-.3 if u0>5 else 0,-.35,f0,0,-85,1.0,-80.5,1.3,-73,1.06,-67.5,-64.0,.5,.25,-85.6,1.06]); q=least_squares(lambda x:res(x,pav),x0,bounds=(lo,hi),x_scale=[5,2,2,.2,.2,.2,300,.1,1,.1,1,.1,1,.1,1,1,.1,.1,1,.1],loss="soft_l1",max_nfev=120); S.append((q.cost,q.x))
    cam=min(S,key=lambda t:t[0])[1][:N]; print("camera f %.0f"%cam[6])
    inv=lambda p,v: least_squares(lambda z: (proj(cam,np.array([[z[0],z[1],v]]))[0]-p),[-70,4.5]).x
    for n,L,vs in (("arete",ARETE,(.6,.7)),("pied",PIED,(.14,)),("bord",[(1151,480),(1014.5,500.5),(878,521),(741.8,540)],(.14,))):
        for p in L: print("  %-5s"%n,p," ".join("v%.2f: a %.1f, a %.2f du bord"%(v,*(lambda z:(z[0],uf(z[0])-z[1]))(inv(np.array(p,float),v))) for v in vs))
