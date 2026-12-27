import numpy as np
# aircraft-local frame, mm, origin = nose axle centre (static): X aft +, Y aircraft-right +, Z up +
K=1.14504
A=lambda u,v:(900+K*u,2100+K*v)
B=lambda u,v:(1900+K*u,2100+K*v)
C=lambda u,v:(1500+K*u,3100+K*v)
D=lambda u,v:(1500+K*u,4100+K*v)
E=lambda u,v:(1500+K*u,4850+K*v)
pp=np.array([2021.5,3030.5])
def rot(yaw,pitch,roll):
    # camera looks along +X (aft) at zero angles, image x -> -Y (aircraft left), image y -> -Z
    fwd=np.array([np.cos(pitch)*np.cos(yaw),np.cos(pitch)*np.sin(yaw),np.sin(pitch)])
    right=np.array([np.sin(yaw),-np.cos(yaw),0.0])
    down=np.cross(fwd,right)
    if down[2]>0: down=-down
    c,s=np.cos(roll),np.sin(roll)
    r2=c*right+s*down; d2=-s*right+c*down
    return np.vstack([r2,d2,fwd])
def proj(p,P):
    f,cx,cy,cz,yaw,pitch,roll=p
    R=rot(yaw,pitch,roll)
    q=(np.atleast_2d(P)-np.array([cx,cy,cz]))@R.T
    return pp+f*q[:,:2]/q[:,2:3], q[:,2]
# observations: (name, 3D, image, wx, wy) weights in 1/px
obs=[
('RF_low',(-23, 132,471),(1195.4,3213),1/25,1/25),
('RF_up', (-23, 145,621),(1037,2432),1/25,1/25),
('LF_low',(-23,-132,471),(2741.6,3182),1/25,1/25),
('LF_up', (-23,-145,621),(2730,2386),1/25,1/25),
('LA_low',(1066,-132,444.6),(2520,3850),1/30,1/40),
('apex',(-84,0,340),C(400,795),0,1/25),
('roller',(228,-80,340),C(650,847),0,1/25),
('lowpiv',(11,0,237),D(370,520),0,1/30),
('ringfront',(40,0,388),C(372,548),0,1/30),
]
R0=181.4
def resid(p):
    r=[]
    for n,P,im,wx,wy in obs:
        q,_=proj(p,P); d=q[0]-np.array(im)
        r+= [d[0]*wx,d[1]*wy]
    # tyre crown silhouette: highest image point of circle radius R0 at y=0
    t=np.linspace(0,np.pi,181); pts=np.c_[-R0*np.cos(t),0*t,R0*np.sin(t)]
    q,z=proj(p,pts); r.append((q[:,1].min()-5000)/25)
    # tyre maximum width near mid height: left/right silhouettes, front part
    t=np.linspace(-0.2,0.9,40)
    for sgn,xobs in ((1,1464),(-1,2344)):
        pts=np.c_[-160*np.cos(t),0*t+sgn*67,160*np.sin(t)]
        q,z=proj(p,pts); r.append(((q[:,0].min() if sgn>0 else q[:,0].max())-xobs)/40)
    return np.array(r)
def lm(p,n=400):
    p=np.array(p,float); lam=1e-2; r=resid(p); c=r@r
    sc=np.array([100,10,5,5,.01,.01,.01])
    for _ in range(n):
        J=np.empty((len(r),7))
        for i in range(7):
            d=np.zeros(7); d[i]=sc[i]*1e-3
            J[:,i]=(resid(p+d)-resid(p-d))/(2*sc[i]*1e-3)*sc[i]
        H=J.T@J; g=J.T@r
        st=np.linalg.solve(H+lam*np.diag(np.diag(H)+1e-9),-g)*sc
        r2=resid(p+st); c2=r2@r2
        if c2<c: p=p+st; r=r2; lam=max(lam/3,1e-9); done=(c-c2)<1e-10; c=c2
        else: lam*=4; done=lam>1e9
        if done: break
    return p,c,J,sc
best=None
for f in (3500,5000,7000,10000):
    for cx in (-500,-900,-1500):
        for cz in (100,250):
            p,c,J,sc=lm([f,cx,0,cz,0.0,0.05,0.0])
            if best is None or c<best[1]: best=(p,c,J,sc)
p,c,J,sc=best
print('cost',c)
names='f cx cy cz yaw pitch roll'.split()
cov=np.linalg.pinv(J.T@J); 
for n,v,s in zip(names,p,np.sqrt(np.diag(cov))*sc): print(n, round(float(v),4), '+-', round(float(s),4))
print('pitch deg',np.degrees(p[5]),'yaw deg',np.degrees(p[4]),'roll deg',np.degrees(p[6]))
print('35mm-equivalent focal (24x36, short side 4043 px)', p[0]*24/4043)
for n,P,im,wx,wy in obs:
    q,z=proj(p,P); print(n, np.round(q[0]-np.array(im),1), 'depth',round(float(z[0])))
np.save(__import__('sys').argv[1],p)
