# cam14.py : cale N14NX (TBM 960, AERO 2025, 5184 x 3888) sur les points du modele -> cam14.npy
import sys, numpy as np; sys.path.insert(0,"../../src"); sys.dont_write_bytecode=True
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
import mouv_fus_empennage as M, cotes_fuselage as F, surface_fuselage as S
W0,H0=5184,3888; B=lambda y: -314.2-.9659*(y-43.3); d=lambda y,a,e=0: (float(M.x_derive(y,a))+e,y,a); sg=S.flanc([7.9],[-312.6],1)[0]
O=[("saumon haut ar",(3112,682),(0,103.72,-374.05),4),("direction haut BF",(3487,772),(0,103.65,-400.25),3),("saumon bas ar",(3035,818),d(95.2,-369.07),4),("boudin bas ar",(2031,1704),d(43.3,-314.2,.06),3),("boudin haut ar",(2950,818),d(94.6,float(B(94.6)),.06),4),
("boudin bas av",(1941.7,1603.8),(0,47.2,-309.62),4),("direction bas BF",(3035,2103),(0,27.4,-369.2),3),("tab pied",(2895,2093),d(27.84,-360.63),4),("joint oblique BF",(3403,1042),(0,87.0,-393.4),4),
("NAV ext av",(2813,1127),(8.14,73.83,-351.83),5),("NAV ext ar",(3009,1169.8),(8.04,73.55,-363.27),4),("quille pied av",(1052,3107),(6.4,-16.5,-274.3),4),("quille bas av",(1174.8,3259.8),(8.2,-22.0,-278.2),3),("quille bas ar",(2320.6,2852.9),(8.2,-8.1,-326.8),3),("quille pied ar",(2402,2666),(6.9,.3,-331.0),5),("statique",(2059.6,2507.5),tuple(sg),5)]
U=np.array([o[1] for o in O],float); P=np.array([o[2] for o in O],float); SG=np.array([o[3] for o in O],float)
def pr(v,P):
    f=np.exp(v[0])*1000; X=(np.asarray(P,float)-v[4:7])@Rot.from_rotvec(v[1:4]).as_matrix().T; u=X[...,:2]/X[...,2:]; u=u*(1+v[7]*(u**2).sum(-1,keepdims=True)); return np.stack([W0/2+f*u[...,0],H0/2+f*u[...,1]],-1)
def base(pos,c):
    f=np.array(c,float)-pos; f/=np.linalg.norm(f); r=np.cross(f,[0,1.,0]); r/=np.linalg.norm(r); return np.vstack([r,np.cross(f,r),f])
def fit():
    best=None
    for D in (200,300,450):
        for az in (-20,10,40):
            t=np.radians(az); pos=np.array([D*np.cos(t),5,-320+D*np.sin(t)]); v0=np.r_[np.log(3.6),Rot.from_matrix(base(pos,(0,30,-335))).as_rotvec(),pos,0]
            r=least_squares(lambda v:np.r_[((pr(v,P)-U)/SG[:,None]).ravel(),v[7]/.05],v0,loss="soft_l1",x_scale=np.r_[.05,.02,.02,.02,20,5,20,.02],max_nfev=3000)
            if best is None or r.cost<best.cost: best=r
    return best.x
try: V=np.load("cam14.npy")
except Exception: V=None
if __name__=="__main__":
    V=fit(); np.save("cam14.npy",V); e=pr(V,P)-U; print("f %.0f pos %s k1 %.3f eqm %.1f px"%(np.exp(V[0])*1000,np.round(V[4:7],1),V[7],np.sqrt((e**2).mean())))
    for o,q in zip(O,e): print("   %-18s %6.1f %6.1f"%(o[0],*q))
RR=None if V is None else Rot.from_rotvec(V[1:4]).as_matrix(); FF=None if V is None else float(np.exp(V[0])*1000); POS=None if V is None else np.array(V[4:7])
def px(P): return pr(V,np.asarray(P,float))
def rayon(uv):
    uv=np.atleast_2d(np.asarray(uv,float)); u=(uv-[W0/2,H0/2])/FF; w=u.copy()
    for _ in range(8): w=u/(1+V[7]*(w**2).sum(1,keepdims=True))
    q=np.c_[w,np.ones(len(w))]@RR; return POS,q/np.linalg.norm(q,axis=1)[:,None]
def plan(uv,n,dd):
    o,D=rayon(uv); n=np.asarray(n,float); return o+D*((dd-o@n)/(D@n))[:,None]
def inv(f,uv,p0,q0,n=30):
    uv=np.atleast_2d(np.asarray(uv,float)); p=np.full(len(uv),float(p0)); q=np.full(len(uv),float(q0)); e=.05
    for _ in range(n):
        A=px(f(p,q)); J=np.stack([(px(f(p+e,q))-A)/e,(px(f(p,q+e))-A)/e],-1)+np.eye(2)*1e-6; dl=np.einsum("nij,nj->ni",np.linalg.inv(J),uv-A); p=p+np.clip(dl[:,0],-6,6); q=q+np.clip(dl[:,1],-3,3)
    return np.c_[p,q],np.linalg.norm(px(f(p,q))-uv,axis=1)
