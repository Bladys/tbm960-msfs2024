import numpy as np
K=1.14504
A=lambda u,v:(900+K*u,2100+K*v)
B=lambda u,v:(1900+K*u,2100+K*v)
C=lambda u,v:(1500+K*u,3100+K*v)
D=lambda u,v:(1500+K*u,4100+K*v)
E=lambda u,v:(1500+K*u,4850+K*v)
pp=np.array([2021.5,3030.5])
RK=np.radians(15.4); up=np.array([np.sin(RK),0,np.cos(RK)])   # strut axis direction (towards top) in image/ground frame of the official side render
def rot(yaw,pitch,roll):
    fwd=np.array([np.cos(pitch)*np.cos(yaw),np.cos(pitch)*np.sin(yaw),np.sin(pitch)])
    right=np.array([np.sin(yaw),-np.cos(yaw),0.0])
    down=np.cross(fwd,right)
    if down[2]>0: down=-down
    c,s=np.cos(roll),np.sin(roll)
    return np.vstack([c*right+s*down,-s*right+c*down,fwd])
def proj(p,P):
    R=rot(*p[4:7]); q=(np.atleast_2d(P)-p[1:4])@R.T
    return pp+p[0]*q[:,:2]/q[:,2:3], q[:,2]
def ray(p,im):
    R=rot(*p[4:7]); d=np.array([(im[0]-pp[0])/p[0],(im[1]-pp[1])/p[0],1.0])@R
    return p[1:4],d/np.linalg.norm(d)
R0=181.4
names='f cx cy cz yaw pitch roll dS wl wu hd ytyre wt'.split()
sc=np.array([100,10,5,5,.01,.01,.01,5,3,3,3,3,3])
prior={'dS':(0,20),'wl':(132,8),'wu':(145,8),'hd':(150,6),'ytyre':(0,8),'wt':(67,2.5)}
def resid(p):
    f,cx,cy,cz,yaw,pitch,roll,dS,wl,wu,hd,yt,wt=p
    b=dS*up
    r=[]
    def add(P,im,wx,wy,body=True):
        q,_=proj(p,np.array(P,float)+(b if body else 0)); d=q[0]-np.array(im); r.extend([d[0]*wx,d[1]*wy])
    zl=471; zu=471+hd
    add((-23, wl,zl),(1195.4,3213),1/8,1/8)
    add((-23, wu,zu),(1037,2432),1/12,1/12)
    add((-23,-wl,zl),(2741.6,3182),1/8,1/8)
    add((-23,-wu,zu),(2730,2386),1/12,1/12)
    add((1066,-wl,444.6),(2520,3850),1/25,1/40)
    # apex and lower link pivot move with compression: solved from link lengths
    U=np.array([50,0,366.])+b; L=np.array([11,0,237.]); l1=np.hypot(50+84,366-340); l2=np.hypot(11+84,237-340)
    d=np.linalg.norm(U-L); a=(l1**2-l2**2+d*d)/(2*d); h=np.sqrt(max(l1**2-a*a,1)); e=(L-U)/d; n=np.array([e[2],0,-e[0]]); 
    if n[0]>0: n=-n
    Q=U+a*e+h*n
    add(Q,C(400,795),0,1/12,False)
    add((228,-80,340),C(650,847),0,1/15)
    add((11,0,237),D(370,520),0,1/15,False)
    add((40,0,388),C(372,548),0,1/20)
    t=np.linspace(0,np.pi,361); pts=np.c_[-R0*np.cos(t),0*t+yt,R0*np.sin(t)]
    q,z=proj(p,pts); r.append((q[:,1].min()-5000)/10)
    t=np.linspace(-0.2,0.9,40)
    for sgn,xobs in ((1,1464),(-1,2344)):
        pts=np.c_[-160*np.cos(t),0*t+yt+sgn*wt,160*np.sin(t)]
        q,z=proj(p,pts); r.append(((q[:,0].min() if sgn>0 else q[:,0].max())-xobs)/15)
    for n_,(m,s) in prior.items(): r.append((p[names.index(n_)]-m)/s)
    return np.array(r)
def lm(p,n=600):
    p=np.array(p,float); lam=1e-2; r=resid(p); c=r@r
    for _ in range(n):
        J=np.empty((len(r),len(p)))
        for i in range(len(p)):
            d=np.zeros(len(p)); d[i]=sc[i]*1e-3
            J[:,i]=(resid(p+d)-resid(p-d))/2e-3
        H=J.T@J; g=J.T@r
        st=np.linalg.solve(H+lam*np.diag(np.diag(H)+1e-9),-g)*sc
        r2=resid(p+st); c2=r2@r2
        if c2<c: p=p+st; r=r2; lam=max(lam/3,1e-9); done=(c-c2)<1e-10; c=c2
        else: lam*=4; done=lam>1e9
        if done: break
    return p,c,J
best=None
for f in (4000,6000,8000,11000):
    for cx in (-600,-1000,-1600):
        for cz in (120,280):
            p,c,J=lm([f,cx,0,cz,0.0,0.1,0.0,0,132,145,150,0,67])
            if best is None or c<best[1]: best=(p,c,J)
p,c,J=best
cov=np.linalg.pinv(J.T@J)*max(1,c/ max(1,len(resid(p))-len(p)))
print('cost',round(c,2),'n res',len(resid(p)),'n par',len(p))
for n,v,s in zip(names,p,np.sqrt(np.diag(cov))*sc): print(f'{n:6s} {v:10.3f} +- {s:.3f}')
print('pitch %.2f yaw %.2f roll %.2f deg'%tuple(np.degrees(p[[5,4,6]])),' 35mm-eq focal if 4043 px = 24 mm: %.1f mm'%(p[0]*24/4043))
print('residuals (sigma):',np.round(resid(p),2))
np.save(__import__('sys').argv[1],p)
