# -*- coding: utf-8 -*-
"""camera de la photo N755JG (recadrage 1904 x 1020, volet sorti) d'apres les coins des carenages mobiles et fixes ; ecrit cam_n755.npz"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile")
import numpy as np, cotes_aile as G
from scipy.optimize import least_squares
np.set_printoptions(suppress=True,precision=2,linewidth=170)
M=G.tourne_volet(34.); I,C,E=G.RAIL_I,G.RAIL_C,G.RAIL_E
mob=lambda R,s,h,t:G.applique(M,R.pt(s,h,t)); fix=lambda R,s,h,t:np.asarray(R.pt(s,h,t),float)
sb=lambda t:float(E.sht(G.peau(200.2,float(G.a_bf(200.2)),"h"))[0][0]); hb=float(E.sht(G.peau(200.2,float(G.a_bf(200.2)),"h"))[0][1])
P=[("E avant bas",mob(E,0,153,4),(1435,205),1),("E arriere bas",mob(E,262,157,7),(1662.5,363.5),1),("C avant bas",mob(C,0,214,3),(805,488),1),("C arriere bas",mob(C,317,232,3),(1090,668.5),1),("I avant bas",mob(I,0,269,20),(250,744),1),("I arriere bas",mob(I,350,280,19),(537,941.5),1),
   ("C fixe arriere bas",fix(C,-5,213,3),(687.5,444.5),1),("E fixe arriere bas",fix(E,-5,151,5),(1336,167.5),1),("BF bout externe",mob(E,sb(22),hb,22),(1730,290),1),("vis 1",mob(E,114,264,22),(1600,166),.0),("vis 2",mob(E,190,255,22),(1662.5,231.5),.0)]
X=np.array([p[1] for p in P]); U=np.array([p[2] for p in P],float); w=np.array([p[3] for p in P])
def rot(v):
    t=np.linalg.norm(v); k=v/max(t,1e-12); K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def proj(c,X): R=rot(c[3:6]); q=(X-c[:3])@R.T; f=np.exp(c[6]); return np.stack([952+c[7]+f*q[:,0]/q[:,2],510+c[8]+f*q[:,1]/q[:,2]],1)
def init(d,dist,f):
    d=np.array(d,float); d/=np.linalg.norm(d); ce=X.mean(0)+d*dist; z=-d; x=np.cross(z,(0,1,0)); x/=np.linalg.norm(x); y=np.cross(z,x); R=np.stack([x,y,z]); R=R if np.linalg.det(R)>0 else np.stack([-x,y,z]); a=np.arccos(np.clip((np.trace(R)-1)/2,-1,1)); v=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])/(2*np.sin(a))*a; return np.r_[ce,v,np.log(f),0,0]
best=None
for d in ((.75,-.12,.65),(.9,-.2,.4),(.6,-.2,.8),(.8,.05,.6),(.95,-.1,.3)):
    for dist in (900,1800):
        for f in (4000,12000):
            c0=init(d,dist,f)
            r=least_squares(lambda c:np.r_[((proj(c,X)-U)*w[:,None]).ravel(),c[7:9]/300.,(np.linalg.norm(c[:3]-X.mean(0))-2000)/40.],c0,x_scale=np.r_[50,50,50,.05,.05,.05,.1,100,100],max_nfev=3000)
            if best is None or r.cost<best.cost: best=r
c=best.x; q=proj(c,X); d=c[:3]-X.mean(0); print("centre",c[:3],"distance",np.linalg.norm(d),"direction",d/np.linalg.norm(d),"f",np.exp(c[6]),"pp",c[7:9])
for p,a in zip(P,q): print("%-20s photo %s  calcul %s  ecart %s"%(p[0],np.array(p[2]),a.round(1),(np.array(p[2])-a).round(1)))
m=w>0; print("erreur moyenne %.1f px"%np.linalg.norm((q-U)[m],axis=1).mean()); np.savez("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet/cam_n755.npz",c=np.r_[c,0.0])
k=np.exp(c[6])/np.linalg.norm(d)/25.4; print("echelle %.2f px/mm"%k)
