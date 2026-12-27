# photo Daher b : camera (focale balayee) ; cercle de jante R=4.88 po (OD officiel 9.76) ; pneu superellipse
import numpy as np, sys
from scipy.optimize import least_squares
np.set_printoptions(suppress=True,precision=3,linewidth=190)
D='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/outils/'
rim=np.load(D+'b_jante.npy'); T=np.load(D+'b_pneu_brut.npy')
bad={0,4,16,76,80,84,88,92,96,100,104,108,112,288,292,316,332,340,344,348,352,356,328,336}
tire=np.array([r[2:4] for r in T if int(r[0]) not in bad])
CX,CY=750.,500.5; RR=4.88
def conic(P):
    X=(P[:,0]-CX)/1000; Y=(CY-P[:,1])/1000; A=np.c_[X*X,X*Y,Y*Y,X,Y,np.ones_like(X)]; m=A.mean(0)*0
    a,b,c,d,e,f=np.linalg.svd(A)[2][-1]; return np.array([[a,b/2,d/2],[b/2,c,e/2],[d/2,e/2,f]])
Q0=conic(rim)
def pose(f):
    K=np.diag([f/1000,f/1000,1.]); C=K.T@Q0@K; w,V=np.linalg.eigh(C)
    if (w>0).sum()==1: C=-C; w,V=np.linalg.eigh(C)
    i=np.argsort(-w); l1,l2,l3=w[i]; v1,v2,v3=V[:,i].T; sols=[]
    for s1 in (1,-1):
        for s3 in (1,-1):
            n=s1*np.sqrt((l1-l2)/(l1-l3))*v1+s3*np.sqrt((l2-l3)/(l1-l3))*v3
            c=np.linalg.solve(C,n); c/=np.linalg.norm(c)
            if c[2]<0: c=-c
            if n@c<0: n=-n
            e=np.cross(n,[0,1.,0]); e/=np.linalg.norm(e); a=e@C@e; b=2*c@C@e; k=c@C@c; dd=np.sqrt(b*b-4*a*k); r=abs(dd/a)/2
            if not any(np.allclose(n,m,atol=1e-6) for m,_ in sols): sols.append((n,c/r))
    return sols
def frame(n):
    y=np.array([0,1.,0]); e1=y-n*(y@n); e1/=np.linalg.norm(e1); return n,e1,np.cross(n,e1)
def pj(P,f): return np.c_[CX+f*P[:,0]/P[:,2],CY-f*P[:,1]/P[:,2]]
def silh(f,n,O,W,nn,rm,D0):
    ax,e1,e2=frame(n); t=np.linspace(-.24*np.pi,1.24*np.pi,181)+1e-7; c,s=np.cos(t),np.sin(t); h=D0/2-rm
    rad=(np.abs(c)**nn+np.abs(s)**nn)**(-1/nn); z=W/2*rad*c; r=rm+h*rad*s; X=2*z/W; Y=(r-rm)/h
    nz=np.sign(X)*np.abs(X)**(nn-1)/(W/2); nr=np.sign(Y)*np.abs(Y)**(nn-1)/h; L=np.hypot(nz,nr)+1e-12; nz/=L; nr/=L
    c0=-O; Cn,C1,C2=c0@ax,c0@e1,c0@e2; rho=np.hypot(C1,C2); p0=np.arctan2(C2,C1); q=(r+nz*(z-Cn)/np.where(np.abs(nr)>1e-4,nr,1e-4))/rho; m=np.abs(q)<=1; a=np.arccos(np.clip(q,-1,1))
    return [pj((O+z[:,None]*ax+(r*np.cos(p0+g*a))[:,None]*e1+(r*np.sin(p0+g*a))[:,None]*e2)[m],f) for g in (1,-1)]
def dist(o,p):
    a=p[:-1]; b=p[1:]; ab=b-a; L2=(ab**2).sum(1)+1e-12; ap=o[:,None]-a[None]; t=np.clip((ap*ab[None]).sum(2)/L2,0,1); return np.linalg.norm(o[:,None]-(a[None]+t[...,None]*ab[None]),axis=2).min(1)
if __name__=='__main__':
    R=[]
    for f in (900,1100,1300,1500,1700,1900,2100,2300,2600,3000,3500,4200,5500,8000):
        for n,c in pose(f):
            if n[2]<0 : continue
            cc=RR*c
            def res(q):
                zr,W,nn,rm,D0=q; O=cc-zr*n; po=[p for p in silh(f,n,O,W,nn,rm,D0) if len(p)>3]
                if not po: return np.full(len(tire)+2,99.)
                return np.r_[np.min([dist(tire,p) for p in po],axis=0),(W-5.55)/.1,(D0-17.6)/.15]
            best=None
            for rm0 in (5.2,6.0,6.8):
                s=least_squares(res,[-2.3,5.55,2.6,rm0,17.6],bounds=([-4,4.5,1.8,3.5,16.5],[0,6.5,5,8,18.5]),loss='soft_l1',x_scale=[.3,.2,.4,.4,.2],max_nfev=200)
                if best is None or s.cost<best.cost: best=s
            r=res(best.x)[:-2]; O=cc-best.x[0]*n
            R.append((best.cost,f,n,O,best.x)); print(f,'n',n,'cout %.2f rms %.2f'%(best.cost,np.sqrt((r**2).mean())),'zr W nn rm D0',best.x,'centre px',pj(O[None],f)[0],'prof',O[2])
    R.sort(key=lambda t:t[0]); c,f,n,O,x=R[0]; np.savez(D+'cam_b.npz',f=f,n=n,O=O,x=x)
