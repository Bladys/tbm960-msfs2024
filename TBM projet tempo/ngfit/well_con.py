import numpy as np, sys, time
from ba import rot,rots,logR
from lm import least_squares
L=open('well/tracks.txt').read().strip().split('\n'); T=[float(x) for x in L[0].split()[1].split(',')]
obs={}
for l in L[1:]:
    a=l.split(); obs[a[0]]=[None if s=='-' else tuple(map(float,s.split(','))) for s in a[1:]]
FR=[407.06,407.2,407.6,409.0,410.0,411.0,412.0,412.7,413.14,413.34,413.64]; fi=[T.index(t) for t in FR]
drop={'hinL2','rLb','dS2','gr7','dSp','duct','tubL','ductR','gr4','gr5'}
N=[n for n in obs if n not in drop and sum(obs[n][i] is not None for i in fi)>=3 and obs[n][T.index(410.0)]]; ix={n:j for j,n in enumerate(N)}
Bb=np.array([[0,-1,0],[0,0,-1],[1,0,0.]]); pp=np.array([960,540.])
def cam_proj(R,C,X,I):
    P=np.einsum('...ij,...j->...i',R,X-C); z=np.where(P[...,2]>.02,P[...,2],.02); x=P[...,:2]/z[...,None]; r2=np.sum(x*x,-1); return pp+I[0]*x*(1+I[1]*r2+I[2]*r2*r2)[...,None]
def undist(uv,I):
    x=(np.asarray(uv,float)-pp)/I[0]; y=x.copy()
    for _ in range(12): r2=np.sum(y*y,-1,keepdims=True); y=x/(1+I[1]*r2+I[2]*r2*r2)
    return y
tl=np.tan(np.radians(17.)); wc=np.array([-.006,0,.465]); ud=np.array([np.sin(np.radians(17)),0,-np.cos(np.radians(17))])
def axrad(X): d=X-wc; a=d@ud; r=d-np.outer(a,ud); return np.linalg.norm(r,axis=-1),r
KN=dict(aaC=((-.59,.135,1.295),.02),gold=((-.30,-.257,1.95),.035),stL=((-.135,.13,1.47),.03),aaH=((-.62,-.02,1.29),.04),fkB=((-.30,0,1.06),.03))
ci,pi,uv=[],[],[]
for j,n in enumerate(N):
    for k,i in enumerate(fi):
        if obs[n][i]: ci.append(k);pi.append(j);uv.append(obs[n][i])
ci=np.array(ci);pi=np.array(pi);uv=np.array(uv); nc,npt=len(FR),len(N)
HR=[n for n in('hR0','hR1','hR2','hR3','hR4','hR5','hR6','hR7','hRm','rv1','rv2','rv3','rv4') if n in ix]; HLn=[n for n in('hinL0','hinL1','hinL3') if n in ix]; GR=[n for n in N if n.startswith('gr')]
def resid(q,sig=2.0,wcon=1.0,full=False):
    cam=q[:6*nc].reshape(nc,6); X=q[6*nc:6*nc+3*npt].reshape(npt,3); I=q[-5:-2]; a,b=q[-2:]
    R=rots(cam[:,3:])@Bb; e=(cam_proj(R[ci],cam[ci,:3],X[pi],I)-uv); 
    w=1/np.sqrt(np.sqrt(1+np.sum((e/ (2.5*sig))**2,1))); rr=[(e*w[:,None]/sig).ravel()]; con=[];lab=[]
    def add(l,v,s): v=np.atleast_1d(v).ravel(); con.append(v/s); lab.append((l,v))
    for n,(t,s) in KN.items(): add(n,X[ix[n]]-np.array(t),s)
    for g in GR: add(g,X[ix[g]][2],.02)
    rad,_=axrad(X[[ix[k] for k in('pA1','pA2','pA3','pA4','pB1','pB2','pB3','pB4')]]); add('placard radius',rad-.157,.008)
    for c,d in(('pA1','pA2'),('pA4','pA3'),('pB1','pB2'),('pB4','pB3'),('aa1','aa2'),('aa3','aa4')): u,v=X[ix[c]],X[ix[d]]; add(c+d+' sym',[ (u[1]+v[1])/2,(u[0]-v[0]),(u[2]-v[2])],.015)
    h=X[[ix[n] for n in HR]]; add('hinge R',np.c_[h[:,1]-(-.379+a*(h[:,0]-.07)),h[:,2]-(2.076+b*(h[:,0]-.07))],.008)
    h=X[[ix[n] for n in HLn]]; add('hinge L',np.c_[h[:,1]+(-.379+a*(h[:,0]-.07)),h[:,2]-(2.076+b*(h[:,0]-.07))],.012)
    if 'rLp' in ix: u,v=X[ix['rLp']],X[ix['lvE']]; add('lever sym',[u[1]+v[1],u[0]-v[0],u[2]-v[2]],.04)
    def col(l,p,q_,m,s): p,q_,m=X[ix[p]],X[ix[q_]],X[ix[m]]; d=q_-p; add(l,np.cross(m-p,d)/(np.linalg.norm(d)+1e-6),s)
    col('rod line t','lvE','clv1','rRt',.015); col('rod line b','lvE','clv1','rRb',.012); col('act rod','gold','rod1','rod2',.01); col('act head','gold','rod1','scA',.06); col('act eye','gold','rod1','eye',.08)
    add('ab',[(a-.025)/.03,(b-.05)/.04],1.); add('I',[(I[0]-900)/250,(I[1]+.2)/.15,(I[2]-.05)/.08],1.)
    d=np.diff(cam,axis=0); dt=np.diff(FR); con.append((d[:,:3]/dt[:,None]).ravel()/4.); con.append((d[:,3:]/dt[:,None]).ravel()/2.)
    c=np.concatenate(con)*wcon; out=np.concatenate([rr[0],c]); return (out,e,lab) if full else out
def pose0(k,I,p0):   # resection with known points + ground/hinge ignored
    i=fi[k]; ns=[n for n in KN if obs[n][i]]; A=np.array([KN[n][0] for n in ns]); o=np.array([obs[n][i] for n in ns])
    def f(p): R=rot(p[3:])@Bb; return np.r_[((cam_proj(R,p[:3],A,I)-o)/8).ravel(),(p-p0)/np.array([.6,.6,.4,.3,.3,.3])]
    return least_squares(f,p0,x_scale=[.2]*6,loss='soft_l1',max_nfev=200)
if __name__=='__main__':
    t0=time.time(); best=None
    from itertools import product
    for f0,k1 in((800,-.25),(1000,-.2),(1250,-.1)):
        I=np.array([f0,k1,.05]); seeds=[]
        for x0,y0,z0 in product((-1.8,-2.6,-3.6),(-.1,.3,.8),(1.0,1.5)):
            s=pose0(FR.index(410.0),I,np.array([x0,y0,z0,0,0,0.])); seeds.append((s.cost,s.x))
        seeds.sort(key=lambda s:s[0]); p=seeds[0][1]; cams=[None]*nc; k0=FR.index(410.0); cams[k0]=p
        for rng in(range(k0+1,nc),range(k0-1,-1,-1)):
            pr=p
            for k in rng: pr=pose0(k,I,pr).x; cams[k]=pr
        cams=np.array(cams); R=rots(cams[:,3:])@Bb; X=[]
        for j,n in enumerate(N):
            if n in KN: X.append(np.array(KN[n][0],float)); continue
            A=np.zeros((3,3));b=np.zeros(3)
            for k,i in enumerate(fi):
                if obs[n][i]: d=R[k].T@np.r_[undist(obs[n][i],I),1]; d/=np.linalg.norm(d); M=np.eye(3)-np.outer(d,d); A+=M; b+=M@cams[k,:3]
            A+=np.eye(3)*.003; b+=.003*np.array([-.9,0,2.0]); x=np.linalg.solve(A,b)
            if n.startswith('gr'):
                d=R[k0].T@np.r_[undist(obs[n][T.index(410.0)],I),1]; x=cams[k0,:3]+d*(-cams[k0,2]/min(d[2],-1e-2)) if d[2]<0 else x
            X.append(np.clip(x,[-6,-3,-.1],[3,3,3.]))
        q=np.r_[cams.ravel(),np.array(X).ravel(),I,.025,.05]; xs=np.r_[np.tile([.1,.1,.1,.03,.03,.03],nc),np.tile([.05]*3,npt),[60,.05,.03,.02,.02]]
        s=least_squares(lambda q:resid(q,6.,1.),q,x_scale=xs,max_nfev=25); s=least_squares(lambda q:resid(q,2.,1.),s.x,x_scale=xs,max_nfev=40)
        r,e,lab=resid(s.x,2.,1.,True); n_=np.linalg.norm(e,axis=1); print(f0,k1,'start pose',p.round(2),'cost %.1f'%s.cost,'median %.2f'%np.median(n_),'I',s.x[-5:].round(3),'%.0f s'%(time.time()-t0),flush=True)
        if best is None or s.cost<best[0]: best=(s.cost,s.x); np.savez('well/con0.npz',q=s.x,N=np.array(N),FR=np.array(FR))
