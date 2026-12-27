# -*- coding: utf-8 -*-
"""Range dans cam900.json les deux solutions de camera de la photo z1ljcq (m_porte900b)."""
import json, sys
from m_porte900b import *
lo=np.array([-125,-12,.5,-1.2,-1.4,-3.2,250,-.4,-88,.6,-84,.7,-79,.7,-74,-72,.2,.1,-88,.6]); hi=np.array([-70,16,16,1.2,1.2,3.2,3000,.4,-80,1.7,-74,1.9,-64,1.6,-58,-54,.8,.6,-82,1.6]); R=[]
for pav in (1.06,None):
    S=[]
    for a0,f0,u0 in itertools.product((-90,-98),(450,900),(0,8)):
        x0=np.array([a0,u0,7,-.3,-.3 if u0>5 else 0,-.35,f0,0,-85,1.0,-80.5,1.3,-73,1.06,-67.5,-64.0,.5,.25,-85.6,1.06]); q=least_squares(lambda x:res(x,pav),x0,bounds=(lo,hi),x_scale=[5,2,2,.2,.2,.2,300,.1,1,.1,1,.1,1,.1,1,1,.1,.1,1,.1],loss="soft_l1",max_nfev=120); S.append((q.cost,q.x))
    cam=min(S,key=lambda t:t[0])[1][:N]; d=np.array([np.cos(cam[3])*np.cos(cam[4]),np.sin(cam[4]),np.sin(cam[3])*np.cos(cam[4])]); R.append(dict(C=list(map(float,cam[:3])),M=R_(d,cam[5]).tolist(),f=float(cam[6]),k1=float(cam[7])))
json.dump(R,open("cam900.json","w")); print([ (r["C"],r["f"]) for r in R])
