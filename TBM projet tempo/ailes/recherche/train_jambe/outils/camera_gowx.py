# camera de la photo C-GOWX p.11 (jambe gauche deposee) : pneu (corps de revolution) + axe de tige ; repere jambe x ext, a avant, h haut (depuis centre roue)
import numpy as np
from scipy.optimize import least_squares
np.set_printoptions(suppress=True,precision=3,linewidth=180)
W0,H0=1379,776; CX,CY=W0/2,H0/2
L=np.array([(182,340),(184,370),(190,405),(200,432),(212,455),(228,475),(250,492),(275,505),(300,513)],float)
T=np.array([(350,158),(370,157),(400,161),(420,167),(440,178),(455,187)],float)
R=np.array([(505,235),(525,265),(536,295),(540,310)],float)
BB=np.array([(330,528),(360,530),(400,527),(440,515),(470,495),(490,470)],float)
obs=np.r_[L,T,R,BB]; w=np.r_[np.full(len(L),1.),np.full(len(T),.8),np.full(len(R),.5),np.full(len(BB),.5)]
D0=17.7
def Rot(r):
    t=np.linalg.norm(r); 
    if t<1e-9: return np.eye(3)
    k=r/t; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def base(q):
    # colonnes : axes jambe x(ext),a(avant),h(haut) dans camera (droite,bas,profondeur)
    # depart : x vers la camera (-prof), h vers la droite image (15 deg vers le bas), a vers le haut image
    c,s=np.cos(np.radians(15)),np.sin(np.radians(15))
    B0=np.array([[0,s,c],[0,-c,s],[-1,0,0]],float)   # x->(0,0,-1), a->(s,-c,0), h->(c,s,0)
    return Rot(q)@B0
def pj(P,q,O,f):
    C=O+P@base(q).T; return np.c_[CX+f*C[:,0]/C[:,2],CY+f*C[:,1]/C[:,2]]
def profil(W,n,rm,m=161):
    t=np.linspace(-.24*np.pi,1.24*np.pi,m)+1e-7; c,s=np.cos(t),np.sin(t); h=D0/2-rm
    rad=(np.abs(c)**n+np.abs(s)**n)**(-1/n); return rm+h*rad*s,W/2*rad*c,c,s,h
def silh(q,O,f,W=5.6,n=2.5,rm=6.1):
    r,z,c,s,h=profil(W,n,rm); X=2*z/W; Y=(r-rm)/h; nz=np.sign(X)*np.abs(X)**(n-1)/(W/2); nr=np.sign(Y)*np.abs(Y)**(n-1)/h; l=np.hypot(nz,nr)+1e-12; nz/=l; nr/=l
    c0=-base(q).T@O; rho=np.hypot(c0[1],c0[2]); p0=np.arctan2(c0[2],c0[1]); nn=np.where(np.abs(nr)>1e-4,nr,1e-4)
    k=(r+nz*(z-c0[0])/nn)/rho; m=np.abs(k)<=1; a=np.arccos(np.clip(k,-1,1)); out=[]
    for g in (1,-1):
        ph=p0+g*a; out.append(pj(np.c_[z,r*np.cos(ph),r*np.sin(ph)][m],q,O,f))
    return out
def dist(o,p):
    a=p[:-1]; b=p[1:]; ab=b-a; L2=(ab**2).sum(1)+1e-12; ap=o[:,None]-a[None]; t=np.clip((ap*ab[None]).sum(2)/L2,0,1)
    return np.linalg.norm(o[:,None]-(a[None]+t[...,None]*ab[None]),axis=2).min(1)
tige=np.array([(602,405),(695,428)],float)
def ligne(q,O,f): return pj(np.array([[0,0,8.],[0,0,40.]]),q,O,f)
def res(v,f):
    q,O=v[:3],v[3:6]; po=[p for p in silh(q,O,f) if len(p)>3]
    if not po: return np.full(len(obs)+2,99.)
    e=np.min([dist(obs,p) for p in po],axis=0)*w; l=ligne(q,O,f); d=l[1]-l[0]; n=np.array([-d[1],d[0]])/np.linalg.norm(d)
    return np.r_[e,(tige-l[0])@n]
if __name__=='__main__':
    for f in (800,900,1000,1100,1250,1450,1700,2100):
        best=None
        for k in range(12):
            rng=np.random.default_rng(k); zz=17.7*f/365; q0=np.array([rng.uniform(-.3,.3),rng.uniform(-.8,.8),0]); O0=np.array([(355-CX)/f*zz,(340-CY)/f*zz,zz])
            try: s=least_squares(res,np.r_[q0,O0],args=(f,),loss='soft_l1',x_scale=np.r_[.1,.1,.1,2,2,4],max_nfev=200)
            except Exception as e: continue
            if best is None or s.cost<best.cost: best=s
        v=best.x; r=res(v,f); B=base(v[:3]); O=v[3:]
        # angle entre axe roue et rayon visuel ; angle axe roue / axe optique
        vis=-O/np.linalg.norm(O); print('f',f,'cout %.2f'%best.cost,'rms pneu %.2f'%np.sqrt((r[:-2]**2/w**2).mean()),'tige',r[-2:],'O',O,'obliquite roue %.1f'%np.degrees(np.arccos(B[:,0]@vis)),'incl. axe roue/optique %.1f'%np.degrees(np.arccos(-B[2,0])))
        np.save(r'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/outils/cam_gowx_%d.npy'%f,v)
