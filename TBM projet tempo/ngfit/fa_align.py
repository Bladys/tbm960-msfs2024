import numpy as np
from lm import least_squares
from sfm_core import rot,B
Z=np.load('fa/ba.npz'); cams,X,f,N,T=Z['cams'],Z['X'],float(Z['f']),list(Z['N']),list(Z['T'])
P={n:X[i] for i,n in enumerate(N)}
FX=dict(boltU=(-.184,-.051,1.691),boltL=(-.154,-.052,1.585),hol=(-.126,-.131,1.471),hoR=(-.130,.092,1.471),redC=(-.086,-.0075,1.486),clampB=(-.152,.115,1.591))
MV=dict(plug=(.030,-.007,1.104),foot=(.104,.280,.480),loPin=(-.033,.124,1.089))
ax=np.array([-np.sin(np.radians(17)),0,np.cos(np.radians(17))])
AP=dict(apW1=(.256,-.040,1.332),apW2=(.256,.010,1.332),upPin=(-.119,.115,1.379),aftCap=(-.61,.149,1.29))
def app(p,x): return np.exp(p[0])*(rot(p[1:4])@np.asarray(x))+p[4:7]
def fun(p):
    r=[(app(p,P[n])-np.array(t))/.006 for n,t in FX.items()]+[(app(p,P[n])-np.array(t)-p[7]*ax)/.006 for n,t in MV.items()]; return np.concatenate(r)
s=least_squares(fun,[0,0,0,0,0,0,0,0.05],x_scale=[.05,.05,.05,.05,.05,.05,.05,.05],loss='soft_l1'); p=s.x
print('scale %.4f rot(deg) %s t %s  ds(along strut) %.3f D  cost %.2f'%(np.exp(p[0]),np.degrees(p[1:4]).round(2),p[4:7].round(3),p[7],s.cost))
Q={n:app(p,x) for n,x in P.items()}
for n,t in list(FX.items())+list(MV.items()): print('%-7s'%n,'now',Q[n].round(3),'700C2',t,'diff',(Q[n]-np.array(t)-(p[7]*ax if n in MV else 0)).round(3))
for n,t in AP.items(): print('%-7s'%n,'now',Q[n].round(3),'700C2',t,'diff',(Q[n]-np.array(t)).round(3))
# wheel centre and tyre radius check : wheel centre of 700C2 (0,0,.445)+ds*ax
wc=np.array([0,0,.445])+p[7]*ax
for n in('ty1','ty2','ty3','ty4'): d=Q[n]-wc; print(n,Q[n].round(3),'radius %.3f'%np.hypot(d[0],d[2]))
# lamp
c=[Q[k] for k in('scr1','scr2','scr3')]; a,b=c[1]-c[0],c[2]-c[0]; n_=np.cross(a,b); n_/=np.linalg.norm(n_)
if n_[0]<0:n_=-n_
A=np.array([a,b,n_]); cc=np.linalg.solve(A,[a@a/2,b@b/2,0])+c[0]; print('lamp screw circle centre',cc.round(3),'radius %.3f'%np.linalg.norm(cc-c[0]),'normal',n_.round(3),'angles between screws',[round(float(np.degrees(np.arccos(np.clip((u-cc)@(v-cc)/np.linalg.norm(u-cc)/np.linalg.norm(v-cc),-1,1)))),1) for u,v in((c[0],c[1]),(c[1],c[2]),(c[2],c[0]))])
for n in Q: print('%-7s'%n,Q[n].round(3))
np.savez('fa/al.npz',p=p,wc=wc)
