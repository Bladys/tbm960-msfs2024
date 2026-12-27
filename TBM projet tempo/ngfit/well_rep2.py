import numpy as np, time
import well_con2 as W
from well_con2 import *
S={}
for xr in(-2.85,-3.0,-2.7):
    s,e,lab,xs=solve((850,-.28,.07),-3.1,xr,verbose=False); S[xr]=(s,e,lab)
s,e,lab=S[-2.85]; q=s.x; m=len(q); r=resid(q,2.,-2.85); J=np.empty((len(r),m))
for a in range(m):
    h=1e-5*max(1,abs(q[a])); d=np.zeros(m); d[a]=h; J[:,a]=(resid(q+d,2.,-2.85)-resid(q-d,2.,-2.85))/(2*h)
C=np.linalg.pinv(J.T@J+1e-9*np.eye(m)); sd=np.sqrt(np.maximum(np.diag(C),0)); SX=sd[6*nc:6*nc+3*npt].reshape(npt,3); G=lambda xr:S[xr][0].x[6*nc:6*nc+3*npt].reshape(npt,3)
for l,v,sg in lab:
    v=np.asarray(v)
    if np.max(np.abs(v)/sg)>1.2: print('  tension %-14s'%l,v.round(3).ravel().tolist(),'sigma',sg)
n_=np.linalg.norm(e,axis=1); X=G(-2.85)
print('name  n err |  x y z  | formal sd | shift if door rear at -3.0 | at -2.7')
for j,n in enumerate(N):
    if n[:2]=='gr' or n=='gap': continue
    k=pi==j; print('%-5s %2d %.1f | %6.2f %6.2f %6.2f | %.2f %.2f %.2f | %5.2f %5.2f %5.2f | %5.2f %5.2f %5.2f'%(n,k.sum(),np.median(n_[k]),*X[j],*SX[j],*(G(-3.0)[j]-X[j]),*(G(-2.7)[j]-X[j])))
np.savez('well/con2_rep.npz',X=X,SX=SX,N=np.array(N),q=q)
P={n:X[j] for j,n in enumerate(N)}; d=lambda a,b:np.linalg.norm(P[a]-P[b])
print('actuator eye->gold',d('eye','gold').round(3),'dir',((P['eye']-P['gold'])/d('eye','gold')).round(3),'chrome rod seen gold->rod1',d('gold','rod1').round(3))
print('lever B->E',d('lvB','lvE').round(3),'rod E->clv1',d('lvE','clv1').round(3)); H=np.array([-.430,0,2.323]); 
# aft arm pin arc about the trunnion
v=P['aaC']-H; 
for th in(0,60,80,97,109): t=np.radians(th); c,s_=np.cos(t),np.sin(t); print('aft pin after %d deg aft/up:'%th,(H+np.array([c*v[0]+s_*v[2],0,-s_*v[0]+c*v[2]])).round(2)[[0,2]],end=' ')
g=np.array([-.233,0,1.940])-H; E=P['eye']; print()
for th in(0,30,60,80,90,97,109,115): t=np.radians(th); c,s_=np.cos(t),np.sin(t); p_=H+np.array([c*g[0]+s_*g[2],0,-s_*g[0]+c*g[2]]); print('%d deg: pin (%.2f,%.2f) eye-pin %.3f'%(th,p_[0],p_[2],np.hypot(E[0]-p_[0],E[2]-p_[2])),end=' | ')
