import numpy as np
def rot(v):
    th=np.linalg.norm(v)+1e-15; k=v/th; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]])
    return np.eye(3)+np.sin(th)*K+(1-np.cos(th))*K@K
def rots(V):
    th=np.linalg.norm(V,axis=1)+1e-15; k=V/th[:,None]; K=np.zeros((len(V),3,3)); K[:,0,1]=-k[:,2];K[:,0,2]=k[:,1];K[:,1,0]=k[:,2];K[:,1,2]=-k[:,0];K[:,2,0]=-k[:,1];K[:,2,1]=k[:,0]
    s=np.sin(th)[:,None,None]; c=(1-np.cos(th))[:,None,None]; return np.eye(3)[None]+s*K+c*(K@K)
def logR(R):
    c=np.clip((np.trace(R)-1)/2,-1,1); th=np.arccos(c)
    if th<1e-9: return np.zeros(3)
    if np.pi-th<1e-4:
        w,v=np.linalg.eigh((R+R.T)/2); a=v[:,-1]; return a*th
    return th/(2*np.sin(th))*np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])
class BA:
    # camera: x = R(w) X + t ; intr = f,k1,k2
    def __init__(s,ci,pi,uv,pp,free=(1,1,1),hub=1.5,prior=None):
        s.ci,s.pi,s.uv,s.pp,s.free,s.hub=ci,pi,uv,np.array(pp),np.array(free,float),hub; s.prior=prior or []
    def proj(s,cams,X,I):
        R=rots(cams[:,:3]); P=np.einsum('kij,kj->ki',R[s.ci],X[s.pi])+cams[s.ci,3:]
        z=np.where(P[:,2]>1e-3,P[:,2],1e-3); x=P[:,:2]/z[:,None]; r2=np.sum(x*x,1); d=1+I[1]*r2+I[2]*r2*r2
        return s.pp+I[0]*x*d[:,None]
    def res(s,c,X,I): return s.proj(c,X,I)-s.uv
    def cost(s,c,X,I):
        r=s.res(c,X,I)/s.hub; a=np.sum(r*r,1); C=np.sum(np.sqrt(1+a)-1)*s.hub**2
        for j,t,w in s.prior: C+=.5*np.sum(((X[j]-t)*w)**2)
        C+=.5*((I[1]/.3)**2+(I[2]/.3)**2); return C
    def run(s,c,X,I,itn=80,verbose=False):
        c=c.copy();X=X.copy();I=np.array(I,float);nc,npt=len(c),len(X);lam=1e-3;C=s.cost(c,X,I);nq=6*nc+3
        for it in range(itn):
            r=s.res(c,X,I);w=1/np.sqrt(1+np.sum((r/s.hub)**2,1)); n=len(r)
            Jc=np.empty((n,2,6));Jp=np.empty((n,2,3));Ji=np.empty((n,2,3))
            for a in range(6):
                h=1e-6;c2=c.copy();c2[:,a]+=h;c1=c.copy();c1[:,a]-=h;Jc[:,:,a]=(s.proj(c2,X,I)-s.proj(c1,X,I))/(2*h)
            for a in range(3):
                h=1e-6;x2=X.copy();x2[:,a]+=h;x1=X.copy();x1[:,a]-=h;Jp[:,:,a]=(s.proj(c,x2,I)-s.proj(c,x1,I))/(2*h)
            for a,h in enumerate((.1,1e-5,1e-5)):
                i2=I.copy();i2[a]+=h;i1=I.copy();i1[a]-=h;Ji[:,:,a]=(s.proj(c,X,i2)-s.proj(c,X,i1))/(2*h)*s.free[a]
            Hcc=np.zeros((nq,nq));gc=np.zeros(nq);Hpp=np.zeros((npt,3,3));gp=np.zeros((npt,3));Hcp=np.zeros((npt,nq,3))
            for k in range(n):
                i,j=s.ci[k],s.pi[k];J=np.concatenate([Jc[k],Ji[k]],1);idx=np.r_[6*i:6*i+6,nq-3:nq]
                Hcc[np.ix_(idx,idx)]+=w[k]*J.T@J;gc[idx]+=w[k]*J.T@r[k];Hpp[j]+=w[k]*Jp[k].T@Jp[k];gp[j]+=w[k]*Jp[k].T@r[k];Hcp[j][idx]+=w[k]*J.T@Jp[k]
            for j,t,wp in s.prior: Hpp[j]+=np.eye(3)*wp**2;gp[j]+=(X[j]-t)*wp**2
            for a in(1,2): Hcc[nq-3+a,nq-3+a]+=1/.09;gc[nq-3+a]+=I[a]/.09
            ok=False
            for _ in range(12):
                S=Hcc+np.diag(np.diag(Hcc)*lam+1e-7);g=gc.copy();inv=np.linalg.inv(Hpp+np.einsum('ij,jk->ijk',np.einsum('ijj->ij',Hpp)*lam+1e-8,np.eye(3)))
                W=np.einsum('jqa,jab->jqb',Hcp,inv);S=S-np.einsum('jqb,jrb->qr',W,Hcp);g=g-np.einsum('jqb,jb->q',W,gp)
                dc=-np.linalg.solve(S,g);dX=-np.einsum('jab,jb->ja',inv,gp+np.einsum('jqa,q->ja',Hcp,dc))
                c2=c+dc[:-3].reshape(nc,6);I2=I+dc[-3:]*s.free;X2=X+dX;C2=s.cost(c2,X2,I2)
                if np.isfinite(C2) and C2<C: ok=True;imp=(C-C2)/C;c,X,I,C=c2,X2,I2,C2;lam=max(lam/6,1e-11);break
                lam*=6
            if verbose and it%10==0: print(it,round(C,1),I.round(4))
            if not ok or imp<1e-7: break
        s.C=C;return c,X,I
