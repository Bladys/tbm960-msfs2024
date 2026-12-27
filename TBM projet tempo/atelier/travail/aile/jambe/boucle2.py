import sys, numpy as np
sys.path[:0]=['C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile']
import cotes_aile as G
from scipy.optimize import minimize
np.set_printoptions(suppress=True,precision=3,linewidth=190)
BASE=np.array([G.X_JAMBE,G.Y_BAS_FUT,G.A_JAMBE]); H0=G.COMPAS_H0-BASE; B0=G.COMPAS_B0-BASE; _u=lambda v:np.asarray(v,float)/np.linalg.norm(v)
DEP,TDEP=np.array([1.66,2.62,3.98]),_u([.02,-.80,.60]); AN,TAN=np.array([2.25,2.51,.89]),_u([.12,.86,.50]); PI,TPI=np.array([3.45,B0[1]+.42,3.66]),_u([.10,-.93,-.35]); LT=13.5
def anneau(v):
    S=G._coude(H0,B0+np.array([0,6.5*v,0]),G.L_COMPAS,(0,0,1)); s=_u(S-H0); w=np.cross([1.0,0,0],s); w=w if (w[2]>0 or w[1]>0) else -w; X=np.array([1.0,0,0]); return H0+AN[0]*X+AN[1]*s+AN[2]*w,_u(TAN[0]*X+TAN[1]*s+TAN[2]*w)
def herm(P,Tp,Q,Tq,n): t=np.linspace(0,1,n)[:,None]; return (2*t**3-3*t**2+1)*P+(t**3-2*t**2+t)*Tp+(-2*t**3+3*t**2)*Q+(t**3-t**2)*Tq
lg=lambda P: np.linalg.norm(np.diff(P,axis=0),axis=1).sum()
t=np.linspace(0,1,81)[:,None]; from math import comb
Bz=np.hstack([comb(5,k)*t**k*(1-t)**(5-k) for k in range(6)])
def courbe(q,A,ta,C,tc): K=np.array([A,A+ta*q[0],q[2:5],q[5:8],C-tc*q[1],C]); return Bz@K
def energie(P): d=np.diff(P,axis=0); l=np.linalg.norm(d,axis=1); u=d/l[:,None]; k=np.linalg.norm(np.diff(u,axis=0),axis=1)/(.5*(l[1:]+l[:-1])); return (k**2*.5*(l[1:]+l[:-1])).sum()
T=[]; q=np.array([3.0,2.5,2.7,-.2,9.5,3.1,-3.4,8.5]); ordre=[.6,.5,.4,.3,.2,.1,0]+[.7,.8,.9,1.0]; sol={}
for v in ordre:
    A,ta=anneau(v); C=PI+np.array([0,6.5*v,0]); d0=np.linalg.norm(A-DEP); L1=lg(herm(DEP,TDEP*d0,A,ta*d0,60)); L2=LT-L1
    if v==.7: q=sol[.6]
    r=minimize(lambda x,q0=q.copy(): energie(courbe(x,A,ta,C,TPI))+.004*((x-q0)**2).sum()+.02*np.maximum(x[[2,5]]-3.6,0).sum(),q,constraints=[dict(type='eq',fun=lambda x:lg(courbe(x,A,ta,C,TPI))-L2)],bounds=[(.6,9),(.6,9)]+[(2.0,4.2),(-13,6),(-3,14)]*2,method='SLSQP',options=dict(maxiter=400)); q=r.x; sol[v]=q; P=courbe(q,A,ta,C,TPI)
    k=np.linalg.norm(np.diff(np.diff(P,axis=0)/np.linalg.norm(np.diff(P,axis=0),axis=1)[:,None],axis=0),axis=1)/np.linalg.norm(np.diff(P,axis=0),axis=1)[1:]
    print(v,r.success,'L1 %.2f L2 %.2f lg %.3f'%(L1,L2,lg(P)),'E %.2f rayon mini %.2f'%(r.fun,1/k.max()),'d max',P[P[:,2].argmax()],'u',P[:,0].min(),P[:,0].max(),'h',P[:,1].min(),P[:,1].max(),'q',q)
np.save('boucle.npy',np.array([[v,*sol[v]] for v in sorted(sol)]))
