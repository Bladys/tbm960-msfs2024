# calage de la camera du rendu Daher sur la roue (corps de revolution) ; repere jambe : X exterieur (gauche avion), Y haut, A avant ; origine = centre roue ; unite pouce
import sys, numpy as np
from scipy.optimize import least_squares
B=sys.argv[1]
z=np.load(B+'/bords_rendu.npz'); rim=z['rim']; T=z['tire']; low=np.load(B+'/pneu_bas.npy')
top=T[(T[:,2]>=-138)&(T[:,2]<=30)][:,:2]; lo=low[(low[:,4]>4.5)][:,2:4]
bad=[i for i,p in enumerate(lo) if False]
D0=17.9
def cam(p):
    f,psi,Cx,Cy,Ca,pit,rol=p[:7]
    d=np.array([np.cos(psi),0,-np.sin(psi)]); r=np.array([np.sin(psi),0,np.cos(psi)]); u=np.array([0,1.,0])
    # tangage puis roulis
    d2=np.cos(pit)*d+np.sin(pit)*u; u2=-np.sin(pit)*d+np.cos(pit)*u
    r3=np.cos(rol)*r+np.sin(rol)*u2; u3=-np.sin(rol)*r+np.cos(rol)*u2
    return f,np.array([Cx,Cy,Ca]),np.array([r3,-u3,d2])
def proj(P,p):
    f,C,R=cam(p); q=(P-C)@R.T; return np.c_[960+f*q[:,0]/q[:,2],540+f*q[:,1]/q[:,2]]
def profil(W,n,rm,m=241):
    # superellipse exterieure du pneu, z lateral (exterieur +), r rayon
    t=np.linspace(-.25*np.pi,1.25*np.pi,m); c,s=np.cos(t),np.sin(t)
    h=D0/2-rm
    # superellipse en coordonnees polaires (pas de singularite)
    rad=(np.abs(c)**n+np.abs(s)**n)**(-1/n); zz=W/2*rad*c; rr=rm+h*rad*s
    # normale par le gradient de la fonction implicite
    X=2*zz/W; Y=(rr-rm)/h
    nz=np.sign(X)*np.abs(X)**(n-1)/(W/2); nr=np.sign(Y)*np.abs(Y)**(n-1)/h
    L=np.hypot(nz,nr)+1e-12; return rr,zz,nr/L,nz/L
def silh(p,W,n,rm):
    r,zz,nr,nz=profil(W,n,rm); f,C,R=cam(p)
    rho=np.hypot(C[1],C[2]); ph0=np.arctan2(C[2],C[1]); ok=np.abs(nr)>1e-3
    q=np.where(ok,r+nz*(zz-C[0])/np.where(ok,nr,1),1e9)/rho
    m=np.abs(q)<=1; a=np.arccos(np.clip(q,-1,1)); out=[]
    for sg in (1,-1):
        ph=ph0+sg*a; P=np.c_[zz,r*np.cos(ph),r*np.sin(ph)][m]; out.append(P)
    return out
def dist(obs,poly):
    # distance signee approx d'un point observe a la courbe (polyligne)
    a=poly[:-1]; b=poly[1:]; ab=b-a; L2=(ab**2).sum(1)+1e-12
    ap=obs[:,None,:]-a[None]; t=np.clip((ap*ab[None]).sum(2)/L2,0,1); q=a[None]+t[...,None]*ab[None]
    d=np.linalg.norm(obs[:,None,:]-q,axis=2); j=d.argmin(1); return d[np.arange(len(obs)),j]
def model_rim(p,Rr,zr,m=361):
    ph=np.linspace(0,2*np.pi,m); return proj(np.c_[np.full(m,zr),Rr*np.cos(ph),Rr*np.sin(ph)],p)
def hullpts(p,W,n,rm):
    return [proj(P,p) for P in silh(p,W,n,rm) if len(P)>3]
def signed(obs,polys,c):
    d=np.min([dist(obs,q) for q in polys],axis=0); return d
def res(v,full=False):
    p=v[:7]; W,n,rm,Rr,zr=v[7:12]
    e1=dist(rim,model_rim(p,Rr,zr))*3
    pol=hullpts(p,W,n,rm)
    if not pol: return np.full(len(rim)+len(top)+len(lo)+3,1e3)
    e2=signed(top,pol,None); e3=np.clip(signed(lo,pol,None),0,6)*.35
    # verticales : axe du piston a x=1442.7(y=402) -> 1442.35 (y=534)
    e4=np.array([p[5]*300, p[6]*300, 0])
    return np.r_[e1,e2,e3,e4]
if __name__=='__main__':
    best=None
    for f0 in (1000,1300,1700,2300,3200):
        for psi in [np.radians(38.7)+np.arctan(470/f0)]:
            # distance telle que le pneu fasse ~365 px : d=17.9*f/365
            dz=17.9*f0/365; X=(1450-960)/f0; ang=psi
            d=np.array([np.cos(ang),0,-np.sin(ang)]); r=np.array([np.sin(ang),0,np.cos(ang)])
            C=-(dz*d+X*dz*r)+np.array([0,(816-540)/f0*dz,0])
            v0=np.r_[f0,psi,C,0,0,5.7,2.6,6.4,5.6,-2.4]
            try: s=least_squares(res,v0,x_scale=np.r_[300,.1,5,5,5,.01,.01,.5,.5,.5,.3,.3],loss='soft_l1',max_nfev=400)
            except Exception as ex: print(f0,ex); continue
            print(f0,round(np.degrees(psi)),'cout',round(s.cost,2),np.round(s.x,3))
            if best is None or s.cost<best.cost: best=s
    np.save(B+'/cam_rendu.npy',best.x); v=best.x; r=res(v)
    n1=len(rim); n2=len(top); print('rms jante',np.sqrt((r[:n1]**2).mean())/3,'pneu haut',np.sqrt((r[n1:n1+n2]**2).mean()),'pneu bas',np.sqrt((r[n1+n2:-3]**2).mean())/.35)
