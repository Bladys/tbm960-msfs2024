exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
from numpy import cos,sin,pi
# courbe : droite 127 deg par A, puis rotation reguliere jusqu'a th1, passant par B
A=np.array([12.19,-116.39]); dA=np.array([cos(127*RAD),sin(127*RAD)]); B=np.array([6.0,-115.81]); th1=182.5
best=None
for l0 in np.arange(-3,1,.05):
    for L in np.arange(3,9,.1):
        t=np.linspace(0,1,200); th=(127+(th1-127)*(t*t*(3-2*t)*.5+.5*t))*RAD; p=A+l0*dA+np.cumsum(np.c_[cos(th),sin(th)],0)*L/200
        e=p[-1]; k=(e[0]-B[0])/-cos(th1*RAD); y=e+k*np.array([cos(th1*RAD),sin(th1*RAD)]); 
        if k<-.3: continue
        c=abs(y[1]-B[1])+.02*abs(L-6)
        if best is None or c<best[0]: best=(c,l0,L,p,k)
c,l0,L,p,k=best; print("cout %.3f depart %.2f longueur %.2f reste %.2f"%(c,l0,L,k))
Q=np.r_[[A+(l0-3)*dA],p,[p[-1]+max(k,0)*np.array([cos(th1*RAD),sin(th1*RAD)])]]
S=np.arange(90,103,.5); q,w,_=au(S); D=dict(np.load("avant.npz")); D.update(np.load("coque.npz")); rng=np.random.default_rng(0); F=[];N=[]
for n in [k[:-2] for k in D if k.endswith("|V") and (":" in k or k[:-2] in ("PP_HABILLAGE_CLAIR","PP_GACHES","PP_CADRE","PP_CADRE_JOINT"))]:
    V,T=D[n+"|V"],D[n+"|T"]
    if not len(T): continue
    t=V[T]; k2=(t.max(1)>[17,4,-122]).all(1)&(t.min(1)<[26,17,-112]).all(1); t=t[k2]
    if not len(t): continue
    a=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2+1e-9; m=int(min(200000,a.sum()*2500)+50); i=rng.choice(len(t),m,p=a/a.sum()); u=rng.random((m,2)); b=u.sum(1)>1; u[b]=1-u[b]; F.append(t[i,0]+(t[i,1]-t[i,0])*u[:,:1]+(t[i,2]-t[i,0])*u[:,1:]); N+=[n]*m
F=np.concatenate(F); N=np.array(N); R=REL(F); kk=(R[2]>-3.7)&(R[2]<-1.4)&(R[3]>-2.3)&(R[3]<1.7); F=F[kk]; N=N[kk]; R=R[:,kk]; ss=np.arange(88,105,.1); cc=au(ss)[0]; sF=np.concatenate([ss[((R[:2,i:i+4000].T[:,None]-cc[None])**2).sum(2).argmin(1)] for i in range(0,len(F),4000)])
for i,s in enumerate(S):
    x=(Q-q[i])@w[i]; t=(Q-q[i])@np.array([-w[i][1],w[i][0]]); j=np.nonzero(np.diff(np.sign(t))!=0)[0]; e=[x[j_]-t[j_]*(x[j_+1]-x[j_])/(t[j_+1]-t[j_]) for j_ in j if abs(x[j_])<3]
    o=[]
    for d0,d1 in ((-3.6,-3.0),(-3.0,-2.5),(-2.5,-2.0),(-2.0,-1.5)):
        g=(np.abs(sF-s)<.12)&(R[2]>d0)&(R[2]<d1)&(R[3]>-2.2)&(R[3]<1.6); o.append("%+.2f %s"%(R[3][g].min(),N[g][R[3][g].argmin()].split(":")[-1][:14]) if g.any() else "   -")
    print("s %.1f  e voulu %s | coque e mini, d -3.6/-3/-2.5/-2/-1.5 : %s"%(s,["%+.2f"%v for v in e],o))
