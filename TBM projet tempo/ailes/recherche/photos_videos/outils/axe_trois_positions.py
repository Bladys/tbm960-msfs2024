"""Same as axe_deux_profils.py plus the third position : at UP the gap between the two halves is 12 +-4 mm (N850BL, D-FHMS read directly at UP).
 unknown per station : centre , UP position of each point , small reference offsets of each picture. Angles fixed at 0 / 10 / 34."""
import sys; sys.dont_write_bytecode=True
O_='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils/'; sys.path.insert(0,O_)
import io,contextlib,numpy as np
with contextlib.redirect_stdout(io.StringIO()): import axe_deux_profils as D
from scipy.optimize import least_squares
A=D.A; N=D.N
Rm=lambda t:(lambda a:np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]))(np.radians(t))
off=[];
for k,(y,fT,mT) in D.RT.items():
    s=A.section(y,6.5,2.0,0.)[1]; o=np.argsort(s[0]); O0,zt0=N.axe(y,0.)
    a=[N.plan(D.pT,u,y+.05) for u in fT]; aT=np.mean([q[0] for q in a]); zT=a[0][1]-np.interp(a[0][0],s[0][o],s[1][o]); fL,mL=D.RL[k]
    if fL is not None: b=[D.planL(D.pL,u,-y) for u in fL]; aL=np.mean([q[0] for q in b]); zL=b[0][1]-np.interp(b[0][0],s[0][o],s[1][o]); off.append((aT-aL,zL))
    else: aL=aT-np.mean([q[0] for q in off]); zL=np.mean([q[1] for q in off])
    PT=np.array([N.plan(D.pT,u,y+.05)-[aT,zt0+zT] for u in mT]); PL=np.array([D.planL(D.pL,u,-y)-[aL,zt0+zL] for u in mL]); n=len(PT)
    def f(x):
        C=x[:2]; U=x[2:2+2*n].reshape(n,2); oT=x[2+2*n:4+2*n]; oL=x[4+2*n:6+2*n]
        r=[((C+(U-C)@Rm(10.).T+oT-PT)/.004).ravel(),((C+(U-C)@Rm(34.).T+oL-PL)/.004).ravel(),[(U[0,0]-.012)/.004],oT/np.array([.004,.008]),oL/np.array([.004,.008])]; return np.concatenate(r)
    x0=np.r_[.01,-.25,PT.ravel(),0,0,0,0]; q=least_squares(f,x0); J=q.jac; cov=np.linalg.pinv(J.T@J)*max(1,2*q.cost/max(1,len(q.fun)-len(x0)+4)); ref={'OUTER':5.421,'MIDDLE':5.548,'ROOT':5.690}[k]
    C=q.x[:2]; c=A.c(y); le=A.LE(y) if hasattr(A,'LE') else 4.7695-.25*c
    print('%-7s |Y| %.2f centre %.3f aft of the fixed rear edge (+-%.3f) , %.3f below stowed TE level (+-%.3f) = arm %.3f (a %.1f), x/c %.3f, depth %.3f c ; cost %.1f for %d values ; offsets TO %s LDG %s ; UP front low corner %s'%(k,y,C[0],cov[0,0]**.5,-C[1],cov[1,1]**.5,ref+C[0],43.25-(ref+C[0])/.0254,(ref+C[0]-le)/c,-C[1]/c,q.cost,len(q.fun),np.round(1000*q.x[2+2*n:4+2*n],1),np.round(1000*q.x[4+2*n:6+2*n],1),np.round(q.x[2:4],3)))
    # same with the common axis imposed
    Cc=np.array([5.7339-.0630*y-ref,-.217*c]); g=lambda z: f(np.r_[Cc,z]); q2=least_squares(g,x0[2:]); print('        common axis imposed : cost %.1f'%q2.cost,' offsets TO',np.round(1000*q2.x[2*n:2+2*n],1),'LDG',np.round(1000*q2.x[2+2*n:4+2*n],1),'UP gap %.1f mm'%(1000*q2.x[0]))
