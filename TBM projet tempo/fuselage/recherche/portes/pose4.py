import numpy as np, sys, time
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
sys.path.insert(0,'.')
import pose_portes as pp
from pose3 import Ysec
W=pp.W; ZT,ZB,ZM=pp.ZT,pp.ZB,pp.ZM; r1=pp.r1
HF,HA=(5.95,-.040),(6.94,-.053)                       # hinge line: arm, Z at both ends (drawing 368.9 / 369.8 pt)
YH=.335
def rmat(w):
    t=np.linalg.norm(w)
    if t<1e-12: return np.eye(3)
    k=w/t; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def proj(q,X):                                        # X: arm, LEFT, Z
    f=np.exp(q[6])*1000; Y=rmat(q[:3])@(X*np.array([1,-1,1])-q[3:6]).T; z=np.where(Y[2]>.2,Y[2],.2); return np.stack([500+q[7]+f*Y[0]/z,319.5+q[8]+f*Y[1]/z],1)
def ray(q,u):
    f=np.exp(q[6])*1000; d=rmat(q[:3]).T@np.array([(u[0]-500-q[7])/f,(u[1]-319.5-q[8])/f,1.]); return q[3:6]*[1,-1,1],d*[1,-1,1]
def rot(P,a0,a1,ang):                                 # right-handed rotation in (arm, right, Z) about the axis a0->a1
    S=np.array([1,-1,1]); k=(np.array(a1)-a0)*S; k/=np.linalg.norm(k); return a0+(rmat(k*ang)@((P-a0)*S))*S
def cabin(X,Z,o):
    y=Ysec(X,Z)*o['kY']+o['dyb']; yh=YH*o['kY']; a0=np.array([HF[0],yh,HF[1]]); a1=np.array([HA[0],yh,HA[1]]); return rot(np.array([X,y,Z]),a0,a1,-o['phi'])
def pilot(X,Z,o):
    a0=np.array([3.844-o['dx'],Ysec(3.844,-.72)*o['kY']-o['dy'],-.72]); a1=np.array([3.874-o['dx'],Ysec(3.874,-1.02)*o['kY']-o['dy'],-1.02]); return rot(np.array([X,Ysec(X,Z)*o['kY'],Z]),a0,a1,o['psi'])
def fixe(k,o):
    y=lambda x,z:Ysec(x,z)*o['kY']
    for i,(a,b) in enumerate(W):
        n='W%d_'%(i+1)
        if k==n+'f': return (a,y(a,ZM),ZM)
        if k==n+'a': return (b,y(b,ZM),ZM)
        if k==n+'t': return ((a+b)/2,y(a,ZT),ZT)
        if k==n+'b': return ((a+b)/2,y(a,ZB),ZB)
    T=dict(CF1=(5.900,-.355),CF2=(5.900,-.62),CF3=(5.900,-.95),CA1=(6.986,-.355),CA2=(6.986,-.62),CA3=(6.986,-.95),PT=(4.437,-.174),PA=(4.637,-.42),PA2=(4.637,-.30))
    if k in T: return (T[k][0],y(*T[k]),T[k][1])
    return dict(HM=(6.44,YH*o['kY'],-.046),FIN=(10.687,.03,1.763),SP=(.415,0,-.93),CR=(5.45,.12,-.004),NW=(2.275,0,o['zn']),ML=(5.19,1.937,o['zl']),MR=(5.19,-1.937,o['zr']))[k]
SETS=(('rear',{**pp.Z1,**pp.Z1w},pp.Z1d,pp.Z1p),('front',{**pp.R1,**pp.R1w},pp.R1d,pp.R1p))
ZL=-1.266
D0=dict(DF=(5.900,ZL),DA=(6.986,ZL),K1=(6.17,-1.25),K2=(6.54,-1.25),K3=(6.85,-1.25)); Q0=dict(QA=(4.637,-.30),QA2=(4.637,-.55),QT=(4.45,-.174),QS=(4.07,-.352),QH=(3.86,-.88))
def eva(i,c,o,parts,log=None):
    t,Af,Dd,Pp=SETS[i]; L=[]
    if 'A' in parts: L+=[(k,m,fixe(k,o)) for k,m in Af.items()]
    if 'D' in parts: L+=[(k,m,cabin(*D0[k],o)) for k,m in Dd.items()]
    if 'P' in parts: L+=[(k,m,pilot(*Q0[k],o)) for k,m in Pp.items()]
    U=proj(c,np.array([l[2] for l in L],float)); out=[]
    for (k,m,_),u in zip(L,U):
        e=r1(m,u); out+=e
        if log is not None: log.append('%s:%s(%s)'%(t[0],k,','.join('%.1f'%(v*m[-1]) for v in e)))
    return out
KEYS=('zn','zl','zr','phi','dyb','psi','kY','dx','dy'); O0=dict(zn=-2.3,zl=-2.3,zr=-2.3,phi=1.75,dyb=0,psi=2.0,kY=1,dx=.03,dy=.03)
def seul(i,pos,f):
    c0=np.r_[Rot.from_matrix(pp.look(np.array(pos,float),(5.2,0,-.9))).as_rotvec(),pos,np.log(f/1000),0,0]
    return least_squares(lambda c:np.array(eva(i,c,O0,'A')+[c[7]/4,c[8]/8]),c0,x_scale=[.01,.01,.01,.3,.3,.3,.05,2,4],loss='soft_l1',f_scale=4,max_nfev=300)
def joint(v,parts='ADP'):
    o=dict(zip(KEYS,v[18:])); c1,c2=v[:9],v[9:18]; return np.array(eva(0,c1,o,parts)+eva(1,c2,o,parts)+[(o['zn']+2.30)/.06,(o['zl']+2.30)/.05,(o['zr']+2.30)/.05,o['dyb']/.02,(o['kY']-1)/.03,(o['dx']-.03)/.03,(o['dy']-.03)/.03,c1[7]/4,c2[7]/4,c1[8]/8,c2[8]/8])
SC=np.array([.01,.01,.01,.3,.3,.3,.05,2,4]*2+[.03,.03,.03,.05,.01,.05,.01,.01,.01])
if __name__=='__main__':
    B=[None,None]
    for i,sg in ((0,1),(1,-1)):
        for d in (10,15):
            for az in (35,50,65):
                r=seul(i,[5.2+sg*d*np.cos(np.radians(az)),-d*np.sin(np.radians(az)),-.5],d*115)
                if B[i] is None or r.cost<B[i].cost: B[i]=r
        c=B[i].x; print(SETS[i][0],'cost %.1f'%B[i].cost,'pos',c[3:6].round(2),'f %.0f'%(np.exp(c[6])*1000),flush=True)
    best=None
    for phi in (1.5,1.9):
        for psi in (1.4,2.1):
            r=least_squares(joint,np.r_[B[0].x,B[1].x,-2.3,-2.3,-2.3,phi,0,psi,1,.03,.03],x_scale=SC,loss='soft_l1',f_scale=3,max_nfev=300)
            print('start',phi,psi,'cost %.2f phi %.1f psi %.1f'%(r.cost,np.degrees(r.x[21]),np.degrees(r.x[23])),flush=True)
            if best is None or r.cost<best.cost: best=r
    r=best; o=dict(zip(KEYS,r.x[18:])); c1,c2=r.x[:9],r.x[9:18]; C=np.linalg.pinv(r.jac.T@r.jac); s2=max(1,2*r.cost/(len(r.fun)-len(r.x))); sd=np.sqrt(np.diag(C)*s2)
    print('cost',round(r.cost,2),'n',len(r.fun),'par',len(r.x))
    for n,c in (('rear',c1),('front',c2)): print(n,'camera pos',c[3:6].round(2),'f px %.0f'%(np.exp(c[6])*1000),'dcx %.1f dcy %.1f'%(c[7],c[8]))
    for i,k in enumerate(KEYS): f=57.2958 if k in('phi','psi') else 1; print('%-4s %8.3f +- %.3f'%(k,r.x[18+i]*f,sd[18+i]*f))
    log=[]; eva(0,c1,o,'ADP',log); eva(1,c2,o,'ADP',log); print('residuals px:',' '.join(log))
    for nm,a in (('fwd',5.9),('aft',6.986)):
        P=np.array([a,Ysec(a,ZL)*o['kY']+o['dyb'],ZL]); Q=cabin(a,ZL,o); yh=YH*o['kY']; zh=np.interp(a,(HF[0],HA[0]),(HF[1],HA[1])); print(nm,'closed',P.round(3),'open',Q.round(3),'chord %.3f'%np.hypot(P[1]-yh,P[2]-zh),'closed from vertical %.1f'%np.degrees(np.arctan2(P[1]-yh,zh-P[2])),'open elevation %.1f'%np.degrees(np.arctan2(Q[2]-zh,Q[1]-yh)))
    # independent check: rays through the free corners cut by the planes of the door ends
    for n,c,u,a in (('rear fwd corner',c1,(527.7,272.3),5.9),('front fwd corner',c2,(650.2,266.9),5.9),('rear aft corner',c1,(638.5,289.6),6.986)):
        p,d=ray(c,u); X=p+d*((a-p[0])/d[0]); print('ray',n,'-> left %.3f  Z %.3f'%(X[1],X[2]))
    for k in ('QA','QA2','QT'): print('pilot',k,'closed',np.round((Q0[k][0],Ysec(*Q0[k])*o['kY'],Q0[k][1]),3),'open',pilot(*Q0[k],o).round(3))
    np.save('pose4.npy',r.x)
