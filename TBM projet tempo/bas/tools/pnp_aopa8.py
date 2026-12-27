import numpy as np, sys
K=1.14504
T=lambda ox,oy:(lambda u,v:(ox+K*u,oy+K*v))
A=T(900,2100);B=T(1900,2100);C=T(1500,3100);D=T(1500,4100);E=T(1500,4850);L=T(100,2250);M=T(2550,2200);N=T(1350,1350)
Z=lambda cx,cy,s:(lambda u,v:(cx+(K*u-600)/s,cy+(K*v-600)/s))
pp=np.array([2021.5,3030.5]); RKd=15.4; RK=np.radians(RKd); up=np.array([np.sin(RK),0,np.cos(RK)])
def rot(yaw,pitch,roll):
    fwd=np.array([np.cos(pitch)*np.cos(yaw),np.cos(pitch)*np.sin(yaw),np.sin(pitch)])
    right=np.array([np.sin(yaw),-np.cos(yaw),0.0]); down=np.cross(fwd,right)
    if down[2]>0: down=-down
    c,s=np.cos(roll),np.sin(roll)
    return np.vstack([c*right+s*down,-s*right+c*down,fwd])
def proj(p,P):
    R=rot(*p[4:7]); q=(np.atleast_2d(P)-p[1:4])@R.T
    return pp+p[0]*q[:,:2]/q[:,2:3], q[:,2]
def ray(p,im):
    d=np.array([(im[0]-pp[0])/p[0],(im[1]-pp[1])/p[0],1.0])@rot(*p[4:7]); return np.array(p[1:4]),d/np.linalg.norm(d)
R0=181.4
names='f cx cy cz yaw pitch roll dS wlR wlL wu hd ytyre wt yin'.split()
sc=np.array([100,10,5,5,.01,.01,.01,5,3,3,3,3,3,3,5])
prior={'dS':(0,40),'wlR':(153,5),'wlL':(158,5),'wu':(172,4),'hd':(152,8),'ytyre':(0,12),'wt':(63,1.5),'yin':(200,60)}
def resid(p,lab=False):
    g=dict(zip(names,p)); f=g['f']; b=g['dS']*up; r=[]; nm=[]
    def add(name,P,im,wx,wy,body=True):
        q,_=proj(p,np.array(P,float)+(b if body else 0)); d=q[0]-np.array(im)
        if wx: r.append(d[0]*wx); nm.append(name+'.x')
        if wy: r.append(d[1]*wy); nm.append(name+'.y')
    zl=471; zu=471+g['hd']
    add('RFlow',(-23, g['wlR'],zl),(1195.4,3213),1/10,1/10); add('RFup',(-23, g['wu'],zu),(1037,2432),1/15,1/15)
    add('LFlow',(-23,-g['wlL'],zl),(2741.6,3182),1/10,1/10); add('LFup',(-23,-g['wu'],zu),(2730,2386),1/15,1/15)
    add('LAlow',(1066,-g['wlL'],444.6),(2510,3850),1/40,1/60)
    U=np.array([50,0,366.])+b; Lw=np.array([11,0,237.]); l1=np.hypot(134,26); l2=np.hypot(95,103)
    d=np.linalg.norm(U-Lw); a=(l1**2-l2**2+d*d)/(2*d); h=np.sqrt(max(l1**2-a*a,1)); e=(Lw-U)/d; n=np.array([e[2],0,-e[0]])
    if n[0]>0: n=-n
    add('apex',U+a*e+h*n,C(400,795),0,1/15,False)
    add('roller',(228,-80,340),C(650,847),0,1/25)
    add('lowpiv',(11,0,237),D(370,520),0,1/20,False)
    add('ring',(40,0,388),C(372,548),0,1/25)
    add('joint',(-240,0,630),(1885,1983),0,1/60)
    add('wellfront',(-23,0,620),(1885,2412),0,1/12)
    for nme,X,Zz,im in (('l1',162,603.5,M(290,460)),('l2',283,593,M(242,608)),('l3',404,587.8,M(208,735))):
        add(nme+'L',(X,-g['yin'],Zz),im,1/15,1/12)
    add('l1R',(162,g['yin'],603.5),L(785,462),1/15,1/12)
    t=np.linspace(0,np.pi,361); q,z=proj(p,np.c_[-R0*np.cos(t),0*t+g['ytyre'],R0*np.sin(t)]); r.append((q[:,1].min()-5000)/12); nm.append('tyretop')
    t=np.linspace(-0.2,0.9,40)
    for sgn,xobs in ((1,1464),(-1,2344)):
        q,z=proj(p,np.c_[-160*np.cos(t),0*t+g['ytyre']+sgn*g['wt'],160*np.sin(t)])
        r.append(((q[:,0].min() if sgn>0 else q[:,0].max())-xobs)/20); nm.append('tyre%+d'%sgn)
    v=np.array([55,g['ytyre'],197.])-p[1:4]; v/=np.linalg.norm(v); ang=np.degrees(np.arcsin(v@up)); r.append((ang-11.9)/0.8); nm.append('forkrim angle')
    ax=np.tan(RK)
    for nme,X,Zz,W,sw,i1,i2 in (('head',330*ax,330,74.,1.5,C(188,850),C(562,850)),('rim',197*ax,197,80.,2.,Z(1920,4860,2.4)(32,590),Z(1920,4860,2.4)(1080,600)),('ring',400*ax,400,117.,4.,C(78,600),C(682,600)),('arm',40,105,44.,1.5,E(772,500),E(1018,500))):
        q,z=proj(p,np.array([[X,0,Zz]],float)+(b if nme in('head','ring') else 0)); px=np.hypot(i1[0]-i2[0],i1[1]-i2[1]); r.append((px*z[0]/f-W)/sw); nm.append('W '+nme)
    for n_,(m,s) in prior.items(): r.append((g[n_]-m)/s); nm.append('prior '+n_)
    return (np.array(r),nm) if lab else np.array(r)
def lm(p,n=800):
    p=np.array(p,float); lam=1e-2; r=resid(p); c=r@r
    for _ in range(n):
        J=np.empty((len(r),len(p)))
        for i in range(len(p)):
            d=np.zeros(len(p)); d[i]=sc[i]*1e-3; J[:,i]=(resid(p+d)-resid(p-d))/2e-3
        H=J.T@J; g=J.T@r; st=np.linalg.solve(H+lam*np.diag(np.diag(H)+1e-9),-g)*sc
        r2=resid(p+st); c2=r2@r2
        if c2<c: p=p+st; r=r2; lam=max(lam/3,1e-9); done=(c-c2)<1e-10; c=c2
        else: lam*=4; done=lam>1e9
        if done: break
    return p,c,J
def fit():
    best=None
    for f in (6000,10000,18000):
        for cx in (-1100,-2200,-3500):
            for cz in (150,280):
                p,c,J=lm([f,cx,0,cz,0.0,0.2,0.0,20,153,158,172,152,0,64,200])
                if best is None or c<best[1]: best=(p,c,J)
    return best
if __name__=='__main__':
    p,c,J=fit(); r,nm=resid(p,True); dof=len(r)-len(p); cov=np.linalg.pinv(J.T@J)*max(1,c/dof)
    print('cost',round(c,2),'n res',len(r),'n par',len(p))
    for n,v,s in zip(names,p,np.sqrt(np.diag(cov))*sc): print(f'{n:6s} {v:10.3f} +- {s:.3f}')
    print('pitch %.2f yaw %.2f roll %.2f deg'%tuple(np.degrees(p[[5,4,6]])),' 35mm-eq focal (4043 px = 24 mm): %.1f mm'%(p[0]*24/4043),' horizon y',round(pp[1]+p[0]*np.tan(p[5])))
    print('  '.join(f'{n}:{v:.1f}' for n,v in zip(nm,r)))
    np.save(sys.argv[1],p); np.save(sys.argv[2],cov*np.outer(sc,sc))
