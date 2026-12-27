import numpy as np
class Res: pass
def least_squares(fun,p0,x_scale=None,loss='linear',max_nfev=200,**k):
    p=np.array(p0,float); xs=np.ones_like(p) if x_scale is None else np.asarray(x_scale,float)
    def rho(r):
        if loss=='linear': return 0.5*np.sum(r*r),np.ones_like(r)
        z=r*r; return np.sum(np.sqrt(1+z)-1),1/np.sqrt(1+z)
    r=fun(p); c,w=rho(r); lam=1e-2; n=0
    for it in range(max_nfev):
        J=np.empty((len(r),len(p)))
        for i in range(len(p)):
            h=1e-5*xs[i]*10; q=p.copy(); q[i]+=h; q2=p.copy(); q2[i]-=h; J[:,i]=(fun(q)-fun(q2))/(2*h)*xs[i]
        H=(J*w[:,None]).T@J; g=J.T@(w*r); ok=False
        for _ in range(12):
            d=np.linalg.solve(H+lam*np.diag(np.diag(H)+1e-9),-g); q=p+d*xs; r2=fun(q); c2,w2=rho(r2); n+=1
            if np.isfinite(c2) and c2<c:
                dc=(c-c2)/max(c,1e-12); p,r,c,w=q,r2,c2,w2; lam=max(lam/5,1e-9); ok=True; break
            lam*=5
        if not ok or dc<1e-9: break
    s=Res(); s.x=p; s.cost=c; s.fun=r; s.nfev=n; s.jac=J/xs; s.cov=np.linalg.pinv(H)*np.outer(xs,xs); return s
