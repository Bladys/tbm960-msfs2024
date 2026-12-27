"""flap features measured on the two underside photos (RIAT 700A left wing, D-FBNV 940 right wing) with the flap at TO : turned back to UP
 apparent position (arm, |Y|) on the stowed skin -> pixel -> ray -> flap lower skin rotated by 10 deg -> turned back"""
import sys; sys.dont_write_bytecode=True
C="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/"; O='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils/'; sys.path[:0]=[C,O]
import numpy as np, aile_off as A, ortho_dessous as D
from scipy.optimize import brentq
def zq(y,z0,fl): return z0+y*np.tan(np.radians(6.5))+fl*(y/6.0805)**2
def zte(y,z0,fl): return zq(y,z0,fl)-np.sin(np.radians(2))*.75*A.c(y)
def rot3(X,sg,z0,fl,d):
    P=[np.array([5.7339-.0630*y,sg*y,zte(y,z0,fl)-.217*A.c(y)]) for y in (.85,5.06)]; u=P[1]-P[0]; u/=np.linalg.norm(u); u=u*sg; v=np.atleast_2d(X)-P[0]; a=np.radians(d); return v*np.cos(a)+np.cross(u,v)*np.sin(a)+np.outer(v@u,u)*(1-np.cos(a))+P[0]
def zi(arm,y,z0,fl): return float(D.zinf(np.array([arm]),np.array([y]),z0,fl)[0])
def retour(p,rot,W,H,sg,z0,fl,arm,y,d,p2=None,z02=None,fl2=None):
    """p : camera of the plan view ; p2 : camera used for the ray"""
    px=D.proj(p,[[arm,sg*y,zi(arm,y,z0,fl)]],rot,W,H)[0]; q=p if p2 is None else p2; z0b=z0 if z02 is None else z02; flb=fl if fl2 is None else fl2
    F=np.exp(q[6]); r=np.array([(px[0]-W/2)/F,-(px[1]-H/2)/F,1.])@rot(q[3:6]); C0=q[:3]
    t0=np.linalg.norm(C0-np.array([arm,sg*y,1.2]))
    def f(t): X=rot3(C0+t*r,sg,z0b,flb,-d)[0]; return X[2]-zi(X[0],abs(X[1]),z0b,flb)
    ts=np.linspace(t0-1.5,t0+1.5,121); v=[f(t) for t in ts]; k=[i for i in range(120) if v[i]*v[i+1]<0]; i=min(k,key=lambda i:abs(ts[i]-t0)); t=brentq(f,ts[i],ts[i+1]); X=rot3(C0+t*r,sg,z0b,flb,-d)[0]; return X[0],abs(X[1])
if __name__=='__main__':
    x=np.load(C+'riat_cam2.npy'); x10=np.load(O+'riat_cam_volet10.npy'); f=np.load(C+'fb_cam.npy')
    Rr=dict(p=x[:7],rot=D.rotR,W=6720,H=4480,sg=-1,z0=x[7],fl=x[8]); R2=dict(Rr,p2=x10[:7],z02=x10[7],fl2=x10[8]); B=dict(p=f[:7],rot=D.rotF,W=4032,H=2688,sg=1,z0=f[7],fl=f[8])
    PR=[('slot rear edge .87',5.635,.87),('slot rear 2.2',5.553,2.2),('slot rear 3.8',5.46,3.8),('slot rear 4.9',5.39,4.9),('drain in',5.727,2.27),('drain out',5.66,3.32),('TE root',6.080,.80),('TE mid',5.91,2.83),('TE outer 4.77',5.7012+.003,4.77)]
    print('RIAT 700A left : apparent -> UP  (flap 10 deg, two camera solutions), then for 8 and 12 deg')
    for n,a,y in PR:
        r=[retour(arm=a,y=y,d=10,**Rr),retour(arm=a,y=y,d=10,**R2),retour(arm=a,y=y,d=8,**R2),retour(arm=a,y=y,d=12,**R2)]
        print('  %-20s app %.3f/%.3f'%(n,a,y),'  '.join('%.3f/%.3f'%q for q in r),'  fraction %.3f %.3f'%tuple((q[0]-A.LE(q[1]))/A.c(q[1]) for q in r[:2]))
    PB=[('drain in',5.727,2.235),('drain out',5.66,3.29),('slot rear .82',5.595,.82),('slot rear 2.35',5.523,2.35),('slot rear 4.85',5.40,4.85)]
    print('D-FBNV 940 right')
    for n,a,y in PB:
        r=[retour(arm=a,y=y,d=d,**B) for d in (10,8,12)]; print('  %-20s app %.3f/%.3f'%(n,a,y),'  '.join('%.3f/%.3f'%q for q in r),'  fraction %.3f'%((r[0][0]-A.LE(r[0][1]))/A.c(r[0][1])))
