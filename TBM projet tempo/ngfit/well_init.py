import numpy as np, sys
from ba import BA,rot,rots,logR
from lm import least_squares
L=open('well/tracks.txt').read().strip().split('\n'); T=[float(x) for x in L[0].split()[1].split(',')]
obs={}
for l in L[1:]:
    a=l.split(); obs[a[0]]=[None if s=='-' else tuple(map(float,s.split(','))) for s in a[1:]]
N=[n for n in obs if sum(o is not None for o in obs[n])>=4]
nc=len(T); pp=(960,540)
def norm(uv,I):
    x=(np.asarray(uv,float)-pp)/I[0]; y=x.copy()
    for _ in range(8): r2=np.sum(y*y,-1,keepdims=True); y=x/(1+I[1]*r2+I[2]*r2*r2)
    return y
def essential(a,b,rng,itn=400,th=2e-3):
    n=len(a); A=np.c_[b[:,0]*a[:,0],b[:,0]*a[:,1],b[:,0],b[:,1]*a[:,0],b[:,1]*a[:,1],b[:,1],a[:,0],a[:,1],np.ones(n)]
    def fit(ix):
        E=np.linalg.svd(A[ix])[2][-1].reshape(3,3); u,s,v=np.linalg.svd(E); return u@np.diag([1,1,0])@v
    def err(E):
        ha=np.c_[a,np.ones(n)];hb=np.c_[b,np.ones(n)];l=ha@E.T;m=hb@E; return np.abs(np.sum(hb*l,1))/np.sqrt(l[:,0]**2+l[:,1]**2+m[:,0]**2+m[:,1]**2)
    best=None
    for _ in range(itn):
        E=fit(rng.choice(n,8,replace=False)); e=err(E); k=np.sum(np.minimum(e,th))
        if best is None or k<best[0]: best=(k,E)
    e=err(best[1]); inl=e<th; E=fit(np.where(inl)[0]); return E,err(E),inl
def tri(P1,P2,x1,x2):
    X=[]
    for a,b in zip(x1,x2):
        A=np.array([a[0]*P1[2]-P1[0],a[1]*P1[2]-P1[1],b[0]*P2[2]-P2[0],b[1]*P2[2]-P2[1]]); v=np.linalg.svd(A)[2][-1]; X.append(v[:3]/v[3])
    return np.array(X)
def build(f0,ta,tb,seed=0,k1=0.,verbose=False):
    rng=np.random.default_rng(seed); I=np.array([f0,k1,0.]); ia,ib=T.index(ta),T.index(tb)
    com=[n for n in N if obs[n][ia] and obs[n][ib]]; a=norm([obs[n][ia] for n in com],I); b=norm([obs[n][ib] for n in com],I)
    E,e,inl=essential(a,b,rng); u,s,v=np.linalg.svd(E)
    if np.linalg.det(u)<0:u=-u
    if np.linalg.det(v)<0:v=-v
    W=np.array([[0,-1,0],[1,0,0],[0,0,1.]]); best=None
    for R in(u@W@v,u@W.T@v):
        for t in(u[:,2],-u[:,2]):
            X=tri(np.c_[np.eye(3),np.zeros(3)],np.c_[R,t],a,b); z1=X[:,2]; z2=(X@R.T+t)[:,2]; k=np.sum((z1>0)&(z2>0))
            if best is None or k>best[0]: best=(k,R,t,X)
    k,R,t,X=best; X3={n:x for n,x in zip(com,X)}
    cams=[None]*nc; cams[ia]=np.r_[np.zeros(3),np.zeros(3)]; cams[ib]=np.r_[logR(R),t]
    def pnp(i,p0):
        ns=[n for n in X3 if obs[n][i]]; Xs=np.array([X3[n] for n in ns]); o=norm([obs[n][i] for n in ns],I)
        def fr(p): P=Xs@rot(p[:3]).T+p[3:]; z=np.where(P[:,2]>1e-2,P[:,2],1e-2); return ((P[:,:2]/z[:,None]-o)*f0/3).ravel()
        s=least_squares(fr,p0,x_scale=[.05]*3+[.1]*3,loss='soft_l1',max_nfev=150); return s.x,s.cost/len(ns)
    order=sorted(range(nc),key=lambda i:min(abs(T[i]-ta),abs(T[i]-tb))); done=[ia,ib]
    for i in order:
        if cams[i] is not None: continue
        cand=sorted(done,key=lambda j:abs(T[j]-T[i]))[:2]; r=min((pnp(i,cams[j]) for j in cand),key=lambda z:z[1]); cams[i]=r[0]; done.append(i)
    # triangulate the rest
    for n in N:
        if n in X3: continue
        A=[]
        for i in range(nc):
            if obs[n][i]:
                x=norm(obs[n][i],I); P=np.c_[rot(cams[i][:3]),cams[i][3:]]; A+= [x[0]*P[2]-P[0],x[1]*P[2]-P[1]]
        v=np.linalg.svd(np.array(A))[2][-1]; X3[n]=v[:3]/v[3]
    ci,pi,uv=[],[],[]
    for j,n in enumerate(N):
        for i,o in enumerate(obs[n]):
            if o: ci.append(i);pi.append(j);uv.append(o)
    return np.array(cams),np.array([X3[n] for n in N]),I,np.array(ci),np.array(pi),np.array(uv),(k,len(com),int(inl.sum()))
if __name__=='__main__':
    best=None
    for ta,tb in((408.0,412.94),(407.2,413.14),(410.0,407.06)):
        for f0 in(1000,1300,1700):
            try:
                cams,X,I,ci,pi,uv,info=build(f0,ta,tb); ba=BA(ci,pi,uv,pp,hub=1.5); c,x,ii=ba.run(cams,X,I,itn=60)
            except Exception as e: print(ta,tb,f0,'fail',repr(e)[:80]); continue
            e=np.linalg.norm(ba.res(c,x,ii),axis=1); print(ta,tb,f0,info,'cost %.0f f %.0f k1 %.3f k2 %.3f median %.2f px rms %.2f'%(ba.C,ii[0],ii[1],ii[2],np.median(e),np.sqrt(np.mean(e**2))))
            if best is None or ba.C<best[0]: best=(ba.C,c,x,ii)
    np.savez('well/ba0.npz',cams=best[1],X=best[2],I=best[3],N=np.array(N),T=np.array(T),ci=ci,pi=pi,uv=uv)
