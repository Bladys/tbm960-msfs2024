# -*- coding: utf-8 -*-
"""video, face avant (c_pale) : memes points releves que l'auteur, mais avec les vraies sections epaisses du modele ; vrillage du pied libre"""
import sys; sys.dont_write_bytecode=True
import numpy as np, json, io, contextlib
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
sys.argv=["x",W+"cone",W+"refs"]; src=open(W+"cone/echelle.py").read().split("R0=Rot.from_rotvec")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
z=np.load(D+"/fit2.npy")
sys.path.insert(0,W+"nez3/helice/src"); import cotes as K
RR=np.linspace(10.2,44.5,70); SEC=[K.section(r,30) for r in RR]; kn=np.array([10,12,14,17,20,24.])
def pts(sec,r,b,Rb,ab):
    Q=np.vstack(sec); th=PH+2*s72; ax=ab+Q[:,0]*np.sin(b)+Q[:,1]*np.cos(b); tg=Q[:,0]*np.cos(b)-Q[:,1]*np.sin(b)
    return np.stack([ax,r*np.cos(th)-tg*np.sin(th),r*np.sin(th)+tg*np.cos(th)],1)/Rb
def lignes(w,tw):
    f,rv,t=np.exp(w[0]),w[1:4],w[4:7]; Rb,ab,b30=w[7:10]; b=np.radians(b30); A,B=[],[]
    q0=proj(pts(([[0,0]],[[0,0]]),10,b,Rb,ab),f,rv,t)[0]; q1=proj(pts(([[0,0]],[[0,0]]),40,b,Rb,ab),f,rv,t)[0]; u=(q1-q0)/np.linalg.norm(q1-q0); n=np.array([u[1],-u[0]])
    for r,(ex,inn) in zip(RR,SEC):
        d=np.radians(tw(r)); c,s=np.cos(d),np.sin(d); M=np.array([[c,s],[-s,c]]); q=proj(pts((ex@M,inn@M),r,b,Rb,ab),f,rv,t); h=q@n; A.append(q[h.argmin()]); B.append(q[h.argmax()])
    A,B=np.array(A),np.array(B); return (A,B) if A[:,0].mean()<B[:,0].mean() else (B,A)
def res(w,tw,det=False):
    v,ds,e=cam_res(w[:7]); A,B=lignes(w,tw); da,df=dist(BA,A),dist(BF,B)
    if det: return v,ds,e,da,df,A,B
    return np.concatenate([v*1.5,ds,e*.4,da,df,[(w[0]-np.log(f1))/.06,(w[9]-86.1)/1.5,(w[7]-10.05)/.15]])
g0=least_squares(lambda w:res(w,lambda r:0.),z[:10],loss='soft_l1',max_nfev=200); w=g0.x
v,ds,e,da,df,A,B=res(w,lambda r:0.,True); r_=lambda P,L: RR[((P[:,None]-L)**2).sum(2).argmin(1)]
print("modele tel quel : cout %.2f Rb %.2f a %.2f calage %.1f"%(g0.cost,*w[7:10])); print(" BA",list(zip(r_(BA,A).round(1),da.round(1)))); print(" BF",list(zip(r_(BF,B).round(1),df.round(1))))
ppi=np.linalg.norm(A[20]-A[21])/abs(RR[21]-RR[20]); print(" px/po a R20 le long de la pale %.1f"%ppi)
f_=lambda x: np.r_[res(x[:10],lambda r: np.interp(r,kn,np.r_[x[10:15],0.])),x[10:15]/12.]
g=least_squares(f_,np.r_[w,np.zeros(5)],loss='soft_l1',max_nfev=300); x=g.x; J=np.linalg.pinv(g.jac.T@g.jac)*2*g.cost/(len(g.fun)-len(x))
print("vrillage a ajouter R",kn[:5],":",x[10:15].round(1),"+-",np.sqrt(np.diag(J))[10:15].round(1),"cout %.2f calage %.1f"%(g.cost,x[9]))
