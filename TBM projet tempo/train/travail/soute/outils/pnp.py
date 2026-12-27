# pose des images fixes de la video (187,2 s ; 189,9 s ; 182,0 s) par rapport a l'ouverture du ventre et aux trappes de cotes_train.py
import sys, math, numpy as np
from scipy.optimize import least_squares
SP="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,SP+"/train/travail/soute/outils"); sys.dont_write_bytecode=True
import cale as C, cotes_train as K
Z=np.load(SP+"/train/travail/soute/outils/cale2.npz"); I0=Z["q"][-3:]; YV=K.y_ventre; XP=K.paroi_puits
def porte(c,u,a,v=0.):
    """point de la trappe ouverte : a u de la charniere, v au-dessus de la face exterieure (trappe fermee)"""
    return K._pt(K.m_porte(c,K.ouverture(c)),(c*(K.x_charniere(a)-u),YV(a)+v,a))
G_AR=(XP(-91.8),YV(-91.8),-91.8); D_AR=(-XP(-91.8),YV(-91.8),-91.8)
def rot(v): return C.rots(np.asarray(v,float)[None])[0]
class Cam:
    def __init__(s,w): s.c=np.array(w[:3]); s.R=rot(w[3:6]); s.I=np.array([w[6],I0[1],I0[2]])
    def px(s,X):
        P=(np.atleast_2d(np.asarray(X,float))-s.c)@s.R.T; z=np.where(P[:,2]>.05,P[:,2],.05); x=P[:,:2]/z[:,None]; r2=(x*x).sum(1); return np.array([960,540])+s.I[0]*x*(1+s.I[1]*r2+s.I[2]*r2*r2)[:,None]
    def und(s,u,v):
        d=(np.array([u,v],float)-[960,540])/s.I[0]; x=d.copy()
        for _ in range(80): r2=x@x; x=d/(1+s.I[1]*r2+s.I[2]*r2*r2)
        return x
    def ray(s,u,v): d=s.R.T@np.r_[s.und(u,v),1]; return s.c,d/np.linalg.norm(d)
    def pl(s,u,v,ax,val): p,d=s.ray(u,v); return p+(val-p[ax])/d[ax]*d
def pose(P2,P3,lignes=(),f=None,depart=(),sf=.03):
    """lignes : (pixel, point 3D p, point 3D q) = le pixel est sur la projection de la droite pq"""
    f=f or I0[0]; P2=np.array(P2,float); P3=np.array(P3,float)
    def res(w):
        k=Cam(w); r=[((k.px(P3)-P2)/3.).ravel()]
        for (m,p,q) in lignes: a,b=k.px([p,q]); d=(b-a)/(np.linalg.norm(b-a)+1e-9); e=np.array(m)-a; r.append([(e[0]*d[1]-e[1]*d[0])/3.])
        r.append([(w[6]-f)/(f*sf)]); return np.concatenate([np.ravel(x) for x in r])
    best=None
    for c0 in depart:
        for cib in ((0,-20,-85),(3,-22,-88),(6,-25,-85)):
            z=np.array(cib,float)-np.array(c0,float); z/=np.linalg.norm(z)
            for up in ((0,1,0),(0,0,1),(0,0,-1),(1,0,0),(-1,0,0)):
                x=np.cross(z,up); n=np.linalg.norm(x)
                if n<1e-3: continue
                x/=n; x=-x if False else x; y=np.cross(z,x); R=np.array([x,y,z]); 
                if np.linalg.det(R)<0: R[0]*=-1
                th=math.acos(np.clip((np.trace(R)-1)/2,-1,1)); v=np.zeros(3) if th<1e-9 else th/(2*math.sin(th)+1e-12)*np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])
                if math.pi-th<1e-3: continue
                try: s=least_squares(res,np.r_[c0,v,f],x_scale=[3,3,3,.2,.2,.2,30],loss="soft_l1",max_nfev=300)
                except Exception: continue
                if best is None or s.cost<best.cost: best=s
    return best,Cam(best.x)
