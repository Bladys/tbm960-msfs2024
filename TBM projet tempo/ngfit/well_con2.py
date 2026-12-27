import numpy as np, sys, time
from itertools import product
from ba import rot,rots
from lm import least_squares
import well_con as w
from well_con import obs,T,FR,fi,N,ix,Bb,pp,cam_proj,undist,axrad,ci,pi,uv,nc,npt,HR,HLn,GR
KN=dict(aaC=((-.59,.135,1.295),.03),gold=((-.30,-.257,1.95),.04),stL=((-.135,.13,1.47),.05),aaH=((-.62,-.02,1.29),.06),fkB=((-.30,0,1.10),.08))
RH=[n for n in('rh1','rh2','rh4','rh5') if n in ix]; TR=[n for n in('trn1','trn2','trn4') if n in ix]
def resid(q,sig=2.0,xr=-2.85,full=False,sA=.012,sB=.012):
    cam=q[:6*nc].reshape(nc,6); X=q[6*nc:6*nc+3*npt].reshape(npt,3); I=q[-5:-2]; a,b=q[-2:]
    R=rots(cam[:,3:])@Bb; e=(cam_proj(R[ci],cam[ci,:3],X[pi],I)-uv); wt=1/np.sqrt(np.sqrt(1+np.sum((e/(2.5*sig))**2,1))); con=[];lab=[]
    def add(l,v,s): v=np.atleast_1d(v).ravel(); con.append(v/s); lab.append((l,v,s))
    for n,(t,s) in KN.items(): add(n,X[ix[n]]-np.array(t),s)
    for g in GR: add(g,X[ix[g]][2],.03)
    rad,_=axrad(X[[ix[k] for k in('pA1','pA2','pA3','pA4','pB1','pB2','pB3','pB4')]]); add('placard radius',rad-.157,.012)
    for c,d in(('pA1','pA2'),('pA4','pA3'),('pB1','pB2'),('pB4','pB3'),('aa1','aa2'),('aa3','aa4')): u,v=X[ix[c]],X[ix[d]]; add(c+d+' sym',[(u[1]+v[1])/2,(u[0]-v[0]),(u[2]-v[2])],.02)
    h=X[[ix[n] for n in HR]]; add('hinge R',np.c_[h[:,1]-(-.379+a*(h[:,0]-.07)),h[:,2]-(2.076+b*(h[:,0]-.07))],.012)
    h=X[[ix[n] for n in HLn]]; add('hinge L',np.c_[h[:,1]+(-.379+a*(h[:,0]-.07)),h[:,2]-(2.076+b*(h[:,0]-.07))],.02)
    h=X[[ix[n] for n in RH]]; add('rear hinge x',h[:,0].mean()-xr,.06)
    for n in TR: add(n+' xz',[(X[ix[n]][0]+.45)/1.5,(X[ix[n]][2]-2.32)/1.5],.1)
    if 'rLp' in ix: u,v=X[ix['rLp']],X[ix['lvE']]; add('lever sym',[u[1]+v[1],u[0]-v[0],u[2]-v[2]],.04)
    def col(l,p,q_,m,s): p,q_,m=X[ix[p]],X[ix[q_]],X[ix[m]]; d=q_-p; add(l,np.cross(m-p,d)/(np.linalg.norm(d)+1e-6),s)
    col('rod line t','lvE','clv1','rRt',.015); col('rod line b','lvE','clv1','rRb',.012); col('act rod','gold','rod1','rod2',.01); col('act head','gold','rod1','scA',.06); col('act eye','gold','rod1','eye',.08)
    add('a',a-.01,sA); add('b',b-.048,sB); add('I',[(I[0]-850)/150,(I[1]+.28)/.1,(I[2]-.07)/.05],1.)
    d=np.diff(cam,axis=0); dt=np.diff(FR); con.append((d[:,:3]/dt[:,None]).ravel()/1.); con.append((d[:,3:]/dt[:,None]).ravel()/2.)
    out=np.concatenate([(e*wt[:,None]/sig).ravel(),np.concatenate(con)]); return (out,e,lab) if full else out
def solve(I0,x0,xr,verbose=True,n1=30,n2=60,sig=2.):
    I=np.array(I0,float); w.KN.update(KN); k0=FR.index(410.0); seeds=[]
    for y0,z0 in product((-.1,.15,.4),(1.3,1.7)):
        s=w.pose0(k0,I,np.array([x0,y0,z0,0,0,0.])); seeds.append((s.cost,s.x))
    seeds.sort(key=lambda s:s[0]); p=seeds[0][1]; cams=[None]*nc; cams[k0]=p
    for rg in(range(k0+1,nc),range(k0-1,-1,-1)):
        pr=p
        for k in rg: pr=w.pose0(k,I,pr).x; cams[k]=pr
    cams=np.array(cams); R=rots(cams[:,3:])@Bb; X=[]
    for n in N:
        if n in KN: X.append(np.array(KN[n][0],float)); continue
        A=np.eye(3)*.003; b=.003*np.array([-.9,0,2.0])
        for k,i in enumerate(fi):
            if obs[n][i]: d=R[k].T@np.r_[undist(obs[n][i],I),1]; d/=np.linalg.norm(d); M=np.eye(3)-np.outer(d,d); A=A+M; b=b+M@cams[k,:3]
        x=np.linalg.solve(A,b)
        if n in HR or n in HLn or n in RH:   # intersect the ray with the hinge plane y=+-.4
            d=R[k0].T@np.r_[undist(obs[n][T.index(410.0)],I),1]; ys=.4 if n in HLn else -.4; t=(ys-cams[k0,1])/d[1]; x=cams[k0,:3]+d*t if 0<t else x
        if n in GR: d=R[k0].T@np.r_[undist(obs[n][T.index(410.0)],I),1]; x=cams[k0,:3]+d*(-cams[k0,2]/min(d[2],-1e-2)) if d[2]<0 else x
        X.append(np.clip(x,[-6,-3,-.1],[3,3,3.]))
    q=np.r_[cams.ravel(),np.array(X).ravel(),I,.01,.048]; xs=np.r_[np.tile([.1,.1,.1,.03,.03,.03],nc),np.tile([.05]*3,npt),[60,.05,.03,.01,.01]]
    s=least_squares(lambda q:resid(q,6.,xr),q,x_scale=xs,max_nfev=n1); s=least_squares(lambda q:resid(q,sig,xr),s.x,x_scale=xs,max_nfev=n2); r,e,lab=resid(s.x,sig,xr,True)
    if verbose: print('f0',I0[0],'x0',x0,'xr',xr,'-> cost %.1f'%s.cost,'median %.2f'%np.median(np.linalg.norm(e,axis=1)),'cam x %.2f'%s.x[6*k0],'I,a,b',s.x[-5:].round(3),flush=True)
    return s,e,lab,xs
if __name__=='__main__':
    t0=time.time(); best=None
    for xr in(-2.85,-3.0,-2.7):
        for f0,x0 in((850,-3.1),(1050,-3.5)):
            s,e,lab,xs=solve((f0,-.28,.07),x0,xr); 
            if best is None or s.cost<best[0]: best=(s.cost,s.x,xr); np.savez('well/con2.npz',q=s.x,xr=xr)
            if time.time()-t0>450: break
