# camera du rendu Daher : repere camera (droite, haut, profondeur). La jambe est verticale dans l'image => axe vertical camera = axe jambe.
# inconnues : f, centre roue (u,v en px, profondeur zw), direction de l'axe de roue (al : angle avec la profondeur dans le plan horizontal ; be : inclinaison verticale), forme pneu W,n,rm, cercle de jante Rr,zr
import sys, numpy as np
from scipy.optimize import least_squares
B=sys.argv[1]
z=np.load(B+'/bords_rendu.npz'); rim=z['rim']; T=z['tire']; low=np.load(B+'/pneu_bas.npy')
top=T[(T[:,2]>=-138)&(T[:,2]<=30)][:,:2]; lo=low[(low[:,4]>4.5)][:,2:4]
D0=17.9
def frame(al,be):
    # axe roue (vers l'exterieur de l'avion) : s'eloigne de la camera et part vers la droite ou la gauche
    n=np.array([np.sin(al)*np.cos(be),np.sin(be),np.cos(al)*np.cos(be)])
    # vecteurs du plan de roue : e1 ~ vertical, e2 = n x e1
    y=np.array([0,1.,0]); e1=y-n*(y@n); e1/=np.linalg.norm(e1); e2=np.cross(n,e1); return n,e1,e2
def center(f,u,v,zw): return np.array([(u-960)/f*zw,(540-v)/f*zw,zw])
def pj(P,f): return np.c_[960+f*P[:,0]/P[:,2],540-f*P[:,1]/P[:,2]]
def profil(W,n,rm,m=241):
    t=np.linspace(-.24*np.pi,1.24*np.pi,m)+1e-7; c,s=np.cos(t),np.sin(t); h=D0/2-rm
    rad=(np.abs(c)**n+np.abs(s)**n)**(-1/n); zz=W/2*rad*c; rr=rm+h*rad*s
    X=2*zz/W; Y=(rr-rm)/h; nz=np.sign(X)*np.abs(X)**(n-1)/(W/2); nr=np.sign(Y)*np.abs(Y)**(n-1)/h
    L=np.hypot(nz,nr)+1e-12; return rr,zz,nr/L,nz/L
def silh(v):
    f,u,vv,zw,al,be,W,n,rm=v[:9]; ax,e1,e2=frame(al,be); O=center(f,u,vv,zw)
    r,zz,nr,nz=profil(W,n,rm); c=-O; Cn,C1,C2=c@ax,c@e1,c@e2   # camera dans repere roue
    rho=np.hypot(C1,C2); p0=np.arctan2(C2,C1); nn=np.where(np.abs(nr)>1e-4,nr,1e-4)
    q=(r+nz*(zz-Cn)/nn)/rho; m=np.abs(q)<=1; a=np.arccos(np.clip(q,-1,1)); out=[]
    for sg in (1,-1):
        ph=p0+sg*a; P=O+zz[:,None]*ax+(r*np.cos(ph))[:,None]*e1+(r*np.sin(ph))[:,None]*e2; out.append(pj(P[m],f))
    return out
def cercle(v,R,zc,m=361):
    f,u,vv,zw,al,be=v[:6]; ax,e1,e2=frame(al,be); O=center(f,u,vv,zw); ph=np.linspace(0,2*np.pi,m)
    return pj(O+zc*ax+R*np.cos(ph)[:,None]*e1+R*np.sin(ph)[:,None]*e2,f)
def dist(obs,poly):
    a=poly[:-1]; b=poly[1:]; ab=b-a; L2=(ab**2).sum(1)+1e-12; ap=obs[:,None,:]-a[None]
    t=np.clip((ap*ab[None]).sum(2)/L2,0,1); q=a[None]+t[...,None]*ab[None]; return np.linalg.norm(obs[:,None,:]-q,axis=2).min(1)
def res(v):
    pol=[p for p in silh(v) if len(p)>3]
    if not pol: return np.full(len(rim)+len(top)+len(lo),50.)
    e1=dist(rim,cercle(v,v[9],v[10]))*4
    e2=np.min([dist(top,q) for q in pol],axis=0); e3=np.clip(np.min([dist(lo,q) for q in pol],axis=0),0,5)*.3
    return np.r_[e1,e2,e3]
lb=[500,1380,780,20,.2,-.3,4.5,1.9,4.5,4.0,-4.5]; ub=[12000,1500,860,900,1.3,.3,7.5,4.5,7.5,6.6,-.5]
if __name__=='__main__':
    sols=[]
    for f0 in (1100,1500,2000,2700,3800,5500):
        zw=17.9*f0/365; al=np.radians(38.7)+0*f0
        # angle axe roue / axe optique (vers la droite) : la ligne de visee est tournee de atan(490/f)
        al=np.radians(38.7)+0; 
        for sgn in (1,-1):
            al0=np.arctan(480/f0)+sgn*np.radians(38.7)
            if not .2<al0<1.3: 
                if sgn==-1: continue
            v0=np.clip(np.r_[f0,1450,816,zw,al0,0.0,5.7,2.6,6.2,5.5,-2.4],np.array(lb)+1e-3,np.array(ub)-1e-3)
            s=least_squares(res,v0,bounds=(lb,ub),x_scale=np.r_[300,3,3,5,.05,.02,.5,.4,.5,.3,.3],loss='soft_l1',max_nfev=300)
            sols.append((s.cost,s.x)); print(f0,sgn,'cout %.2f'%s.cost,np.round(s.x,4))
    sols.sort(key=lambda t:t[0]); v=sols[0][1]; np.save(B+'/cam_rendu2.npy',v); r=res(v); n1,n2=len(rim),len(top)
    print('meilleur',np.round(v,4)); print('rms jante %.3f haut %.3f bas %.3f'%(np.sqrt((r[:n1]**2).mean())/4,np.sqrt((r[n1:n1+n2]**2).mean()),np.sqrt((r[n1+n2:]**2).mean())/.3))
