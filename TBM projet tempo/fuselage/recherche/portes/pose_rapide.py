import numpy as np, sys, time
sys.path.insert(0,'.')
from pose_portes import *
SETS=(('rear',Z1,Z1w,Z1d,Z1p),('front',R1,R1w,R1d,R1p))
def rmat(w):
    t=np.linalg.norm(w); 
    if t<1e-12: return np.eye(3)
    k=w/t; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def proj(q,X):
    f=np.exp(q[6])*1000; Y=rmat(q[:3])@(X*np.array([1,-1,1])-q[3:6]).T; z=np.where(Y[2]>.2,Y[2],.2); return np.stack([500+q[7]+f*Y[0]/z,319.5+q[8]+f*Y[1]/z],1)
def pilf(P,psi,dx,dy):
    a0=AX0+np.array([-dx,Ysec(3.844,-.72)-dy,0]); a1=AX1+np.array([-dx,Ysec(3.874,-1.02)-dy,0]); k=(a0-a1)/np.linalg.norm(a0-a1); return a0+rmat(-k*psi)@(P-a0)
def pts(i,o,parts):
    t,A,B,Dd,Pp=SETS[i]; L=[]
    if 'A' in parts:
        for k,m in A.items():
            X=F[k].copy(); X[1]*=o['kY'] if k not in('FIN','SP') else 1; L.append((k,m,X))
        for k,m in B.items(): L.append((k,m,np.array({'NW':(2.275,0,o['zn']),'ML':(5.19,1.937,o['zl']),'MR':(5.19,-1.937,o['zr'])}[k])))
    if 'D' in parts:
        for k,m in Dd.items(): a,z=D0[k]; L.append((k,m,rotx(np.array([a,(Ysec(a,z)+o['dyb'])*o['kY'],z]),o['phi'],YH*o['kY'],ZH)))
    if 'P' in parts:
        for k,m in Pp.items(): a,z=Q0[k]; L.append((k,m,pilf(np.array([a,Ysec(a,z)*o['kY'],z]),o['psi'],o['dx'],o['dy'])))
    return L
def eva(i,c,o,parts,log=None):
    L=pts(i,o,parts); U=proj(c,np.array([l[2] for l in L])); out=[]
    for (k,m,_),u in zip(L,U):
        e=r1(m,u); out+=e
        if log is not None: log.append((SETS[i][0],k,np.round(e,2)))
    return out
O0=dict(zn=-2.3,zl=-2.3,zr=-2.3,phi=1.75,dyb=0,psi=1.6,kY=1,dx=.03,dy=.03)
def seul(i,pos,f):
    c0=np.r_[Rot.from_matrix(look(np.array(pos,float),(5.2,0,-.9))).as_rotvec(),pos,np.log(f/1000),0,0]
    g=lambda c:np.array(eva(i,c,O0,'A')+[c[7]/4,c[8]/8])
    r=least_squares(g,c0,x_scale=[.01,.01,.01,.3,.3,.3,.05,2,4],loss='soft_l1',f_scale=4,max_nfev=300); return r
def joint(v): 
    c1,c2,o=unpack(v); return np.array(eva(0,c1,o,'ADP')+eva(1,c2,o,'ADP')+[(o['zn']+2.30)/.06,(o['zl']+2.30)/.05,(o['zr']+2.30)/.05,o['dyb']/.02,(o['kY']-1)/.03,(o['dx']-.03)/.03,(o['dy']-.03)/.03,c1[7]/4,c2[7]/4,c1[8]/8,c2[8]/8])
if __name__=='__main__':
    B=[None,None]; t0=time.time()
    for i,sg in ((0,1),(1,-1)):
        for d in (10,15,20):
            for az in (35,50,65):
                p=[5.2+sg*d*np.cos(np.radians(az)),-d*np.sin(np.radians(az)),-.5]
                r=seul(i,p,d*115)
                if B[i] is None or r.cost<B[i].cost: B[i]=r
        c=B[i].x; print(SETS[i][0],'cost %.1f'%B[i].cost,'pos',c[3:6].round(2),'f %.0f'%(np.exp(c[6])*1000),'t %.0fs'%(time.time()-t0),flush=True)
    best=None
    for phi in (1.4,1.6,1.8,2.0):
        for psi in (1.3,1.8):
            v=np.r_[B[0].x,B[1].x,-2.3,-2.3,-2.3,phi,0,psi,1,.03,.03]
            sc=np.array([.01,.01,.01,.3,.3,.3,.05,2,4]*2+[.03,.03,.03,.05,.01,.05,.01,.01,.01])
            r=least_squares(joint,v,x_scale=sc,loss='soft_l1',f_scale=3,max_nfev=200)
            print('start',phi,psi,'cost %.2f phi %.1f psi %.1f'%(r.cost,np.degrees(r.x[21]),np.degrees(r.x[23])),'%.0fs'%(time.time()-t0),flush=True)
            if best is None or r.cost<best.cost: best=r
    r=best; c1,c2,o=unpack(r.x); J=r.jac; C=np.linalg.pinv(J.T@J); s2=max(1,2*r.cost/max(1,len(r.fun)-len(r.x))); sd=np.sqrt(np.diag(C)*s2)
    print('cost',round(r.cost,2),'n',len(r.fun),'par',len(r.x))
    for n,c in (('rear',c1),('front',c2)): print(n,'camera pos',c[3:6].round(2),'f px %.0f'%(np.exp(c[6])*1000),'dcx %.1f dcy %.1f'%(c[7],c[8]))
    for i,k in enumerate(('zn','zl','zr','phi','dyb','psi','kY','dx','dy')):
        f=57.2958 if k in('phi','psi') else 1; print('%-4s %8.3f +- %.3f'%(k,r.x[18+i]*f,sd[18+i]*f))
    log=[]; eva(0,c1,o,'ADP',log); eva(1,c2,o,'ADP',log)
    print('  '.join('%s:%s%s'%(t[0],k,list(e)) for t,k,e in log))
    for nm,a in (('fwd',5.9),('aft',6.986)):
        P=np.array([a,(Ysec(a,-1.266)+o['dyb'])*o['kY'],-1.266]); Q=rotx(P,o['phi'],YH*o['kY'],ZH); ch=np.hypot(P[1]-YH*o['kY'],P[2]-ZH)
        print(nm,'closed',P.round(3),'open',Q.round(3),'chord %.3f'%ch,'closed from vertical %.1f'%np.degrees(np.arctan2(P[1]-YH*o['kY'],ZH-P[2])),'open elevation %.1f'%np.degrees(np.arctan2(Q[2]-ZH,Q[1]-YH*o['kY'])))
    np.save('pose_portes.npy',r.x)
