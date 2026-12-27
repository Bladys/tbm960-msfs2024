import numpy as np
from ba import rots,rot,logR
class FBA:   # fast vectorised bundle adjustment, x=R(w)X+t, intr f,k1,k2
    def __init__(s,ci,pi,uv,pp,free=(1,1,1),hub=1.5,prior=None,kp=.3,fp=None):
        s.ci,s.pi,s.uv,s.pp,s.free,s.hub,s.prior,s.kp,s.fp=np.asarray(ci),np.asarray(pi),np.asarray(uv,float),np.array(pp,float),np.array(free,float),hub,prior or [],kp,fp
    def proj(s,c,X,I,jac=False):
        R=rots(c[:,:3]); P=np.einsum('kij,kj->ki',R[s.ci],X[s.pi])+c[s.ci,3:]; z=np.where(P[:,2]>1e-3,P[:,2],1e-3); x=P[:,:2]/z[:,None]; r2=np.sum(x*x,1); d=1+I[1]*r2+I[2]*r2*r2; uv=s.pp+I[0]*x*d[:,None]
        if not jac: return uv
        n=len(z); dd=I[1]+2*I[2]*r2
        A=np.einsum('i,jk->ijk',d,np.eye(2))+2*dd[:,None,None]*np.einsum('ij,ik->ijk',x,x); A*=I[0]
        Z=np.zeros((n,2,3)); Z[:,0,0]=1/z; Z[:,1,1]=1/z; Z[:,:,2]=-x/z[:,None]; Jt=A@Z; Jp=Jt@R[s.ci]
        Q=np.einsum('kij,kj->ki',R[s.ci],X[s.pi]); Sk=np.zeros((n,3,3)); Sk[:,0,1]=Q[:,2];Sk[:,0,2]=-Q[:,1];Sk[:,1,0]=-Q[:,2];Sk[:,1,2]=Q[:,0];Sk[:,2,0]=Q[:,1];Sk[:,2,1]=-Q[:,0]
        Jw=Jt@Sk   # left-multiplicative update  R<-exp(dw)R
        Ji=np.stack([x*d[:,None],I[0]*x*r2[:,None],I[0]*x*(r2*r2)[:,None]],2)
        return uv,np.concatenate([Jw,Jt],2),Jp,Ji
    def cost(s,c,X,I):
        r=(s.proj(c,X,I)-s.uv)/s.hub; C=np.sum(np.sqrt(1+np.sum(r*r,1))-1)*s.hub**2
        for j,t,w in s.prior: C+=.5*np.sum(((X[j]-t)*w)**2)
        C+=.5*((I[1]/s.kp)**2+(I[2]/s.kp)**2)
        if s.fp: C+=.5*((I[0]-s.fp[0])/s.fp[1])**2
        return C
    def res(s,c,X,I): return s.proj(c,X,I)-s.uv
    def run(s,c,X,I,itn=100):
        c=c.copy();X=X.copy();I=np.array(I,float);nc,npt=len(c),len(X);nq=6*nc+3;lam=1e-3;C=s.cost(c,X,I);bi=6*s.ci[:,None]+np.arange(6)[None]
        for it in range(itn):
            uv,Jc,Jp,Ji=s.proj(c,X,I,True);Ji=Ji*s.free;r=uv-s.uv;w=1/np.sqrt(1+np.sum((r/s.hub)**2,1));J=np.concatenate([Jc,Ji],2);idx=np.concatenate([bi,np.tile(np.arange(nq-3,nq),(len(r),1))],1)
            Hcc=np.zeros((nq,nq));np.add.at(Hcc,(idx[:,:,None],idx[:,None,:]),np.einsum('k,kai,kaj->kij',w,J,J));gc=np.zeros(nq);np.add.at(gc,idx,np.einsum('k,kai,ka->ki',w,J,r))
            Hpp=np.zeros((npt,3,3));np.add.at(Hpp,s.pi,np.einsum('k,kai,kaj->kij',w,Jp,Jp));gp=np.zeros((npt,3));np.add.at(gp,s.pi,np.einsum('k,kai,ka->ki',w,Jp,r))
            Hcp=np.zeros((npt,nq,3));np.add.at(Hcp,(s.pi[:,None],idx),np.einsum('k,kai,kaj->kij',w,J,Jp))
            for j,t,wp in s.prior: Hpp[j]+=np.diag(np.ones(3)*np.asarray(wp)**2);gp[j]+=(X[j]-t)*np.asarray(wp)**2
            for a in(1,2): Hcc[nq-3+a,nq-3+a]+=1/s.kp**2;gc[nq-3+a]+=I[a]/s.kp**2
            if s.fp: Hcc[nq-3,nq-3]+=1/s.fp[1]**2; gc[nq-3]+=(I[0]-s.fp[0])/s.fp[1]**2
            ok=False
            for _ in range(12):
                Hp=Hpp.copy(); dg=np.arange(3); Hp[:,dg,dg]*=1+lam; Hp[:,dg,dg]+=1e-8; inv=np.linalg.inv(Hp); S=Hcc+np.diag(np.diag(Hcc)*lam+1e-7); W=Hcp@inv; S=S-np.einsum('jqb,jrb->qr',W,Hcp,optimize=True); g=gc-np.einsum('jqb,jb->q',W,gp)
                dc=-np.linalg.solve(S,g); dX=-np.einsum('jab,jb->ja',inv,gp+np.einsum('jqa,q->ja',Hcp,dc)); c2=c.copy(); D=dc[:-3].reshape(nc,6)
                for i in range(nc): c2[i,:3]=logR(rot(D[i,:3])@rot(c[i,:3]))
                c2[:,3:]+=D[:,3:]; I2=I+dc[-3:]*s.free; X2=X+dX; C2=s.cost(c2,X2,I2)
                if np.isfinite(C2) and C2<C and I2[0]>200: ok=True;imp=(C-C2)/C;c,X,I,C=c2,X2,I2,C2;lam=max(lam/6,1e-11);break
                lam*=6
            if not ok or imp<1e-7: break
        s.C=C;s.S=S;return c,X,I
