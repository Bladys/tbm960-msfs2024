import numpy as np
from sfm_core import rot,B
L=open('fa/tracks.txt').read().split('\n'); T=[float(x) for x in L[0].split(',')]
obs={}
for l in L[1:]:
    a=l.split(); obs[a[0]]=[None if s=='-' else tuple(map(float,s.split(','))) for s in a[1:]]
bad={'fl2','fl3','rim','led6','dL'}
N=[n for n in obs if n not in bad and sum(o is not None for o in obs[n])>=5]
cams=np.load('fa/cams0.npy'); f=1835.
ci,pi,uv=[],[],[]
for j,n in enumerate(N):
    for i,o in enumerate(obs[n]):
        if o: ci.append(i);pi.append(j);uv.append(o)
ci=np.array(ci);pi=np.array(pi);uv=np.array(uv); nc,npt=len(T),len(N)
def Rm(c): return rot(c[3:6])@B
def tri(j,cams,f):
    A=[];b=[]
    for k in np.where(pi==j)[0]:
        c=cams[ci[k]]; R=Rm(c); d=R.T@np.array([(uv[k,0]-1920)/f,(uv[k,1]-1080)/f,1]); d/=np.linalg.norm(d); M=np.eye(3)-np.outer(d,d); A.append(M); b.append(M@c[:3])
    return np.linalg.lstsq(np.sum(A,0),np.sum(b,0),rcond=None)[0]
X=np.array([tri(j,cams,f) for j in range(npt)])
def res(cams,X,f):
    R=np.array([Rm(c) for c in cams]); P=np.einsum('kij,kj->ki',R[ci],X[pi]-cams[ci,:3]); return np.c_[1920+f*P[:,0]/P[:,2],1080+f*P[:,1]/P[:,2]]-uv
KN=dict(boltU=(-.184,-.051,1.691),boltL=(-.154,-.052,1.585),hol=(-.126,-.131,1.471),hoR=(-.130,.092,1.471),redC=(-.086,-.0075,1.486),clampB=(-.152,.115,1.591),dR=(.071,-.335,1.699))
# weak priors to hold the gauge
G=[(N.index(n),np.array(KN[n])) for n in('boltU','boltL','hol','hoR','clampB','dR')]; wg=1/.01
def lm(cams,X,f,itn=60,hub=1.0,ff=True):
    lam=1e-3; cams=cams.copy();X=X.copy()
    def cost(c,x,ff_):
        r=res(c,x,ff_)/hub; a=np.sum(r*r,1); g=sum(np.sum(((x[j]-t)*wg)**2) for j,t in G)*.05
        return np.sum(np.sqrt(1+a)-1)*hub*hub+g
    C=cost(cams,X,f)
    for it in range(itn):
        r=res(cams,X,f); w=1/np.sqrt(1+np.sum((r/hub)**2,1))
        nq=nc*6+1; Hcc=np.zeros((nq,nq)); gc=np.zeros(nq); Hpp=np.zeros((npt,3,3)); gp=np.zeros((npt,3)); Hcp=np.zeros((npt,nq,3))
        # numeric jac for cams/f, analytic pts
        Jc=np.empty((len(uv),2,6))
        for a in range(6):
            h=1e-6; c2=cams.copy(); c2[:,a]+=h; c1=cams.copy(); c1[:,a]-=h; Jc[:,:,a]=(res(c2,X,f)-res(c1,X,f))/(2*h)
        Jf=(res(cams,X,f+.5)-res(cams,X,f-.5))
        Jp=np.empty((len(uv),2,3))
        for a in range(3):
            h=1e-6; x2=X.copy(); x2[:,a]+=h; x1=X.copy(); x1[:,a]-=h; Jp[:,:,a]=(res(cams,x2,f)-res(cams,x1,f))/(2*h)
        for k in range(len(uv)):
            i,j=ci[k],pi[k]; J=np.zeros((2,7)); J[:,:6]=Jc[k]; J[:,6]=Jf[k]*(1 if ff else 0); idx=np.r_[np.arange(6*i,6*i+6),nq-1]
            Hcc[np.ix_(idx,idx)]+=w[k]*J.T@J; gc[idx]+=w[k]*J.T@r[k]; Hpp[j]+=w[k]*Jp[k].T@Jp[k]; gp[j]+=w[k]*Jp[k].T@r[k]; Hcp[j][idx]+=w[k]*J.T@Jp[k]
        for j,t in G: Hpp[j]+=np.eye(3)*wg*wg*.1; gp[j]+=(X[j]-t)*wg*wg*.1
        ok=False
        for _ in range(10):
            Hc=Hcc+np.diag(np.diag(Hcc)*lam+1e-6); S=Hc.copy(); g=gc.copy(); inv=[]
            for j in range(npt):
                Hi=np.linalg.inv(Hpp[j]+np.diag(np.diag(Hpp[j])*lam+1e-9)); inv.append(Hi); W=Hcp[j]@Hi; S-=W@Hcp[j].T; g-=W@gp[j]
            dc=-np.linalg.solve(S,g); dX=np.array([-inv[j]@(gp[j]+Hcp[j].T@dc) for j in range(npt)])
            c2=cams+dc[:-1].reshape(nc,6); f2=f+dc[-1]; X2=X+dX; C2=cost(c2,X2,f2)
            if C2<C: ok=True; imp=(C-C2)/C; cams,X,f,C=c2,X2,f2,C2; lam=max(lam/6,1e-10); break
            lam*=6
        if not ok or imp<1e-8: break
    return cams,X,f,C,it
cams,X,f,C,it=lm(cams,X,f,hub=2.0)
r=res(cams,X,f); e=np.linalg.norm(r,axis=1); print('BA cost %.1f it %d f %.1f median err %.2f px rms %.2f'%(C,it,f,np.median(e),np.sqrt(np.mean(e**2))))
for j,n in enumerate(N): print('%-7s n%2d err %5.2f  x %7.3f y %7.3f z %7.3f'%(n,np.sum(pi==j),np.sqrt(np.mean(e[pi==j]**2)),*X[j]))
np.savez('fa/ba.npz',cams=cams,X=X,f=f,N=np.array(N),T=np.array(T))
