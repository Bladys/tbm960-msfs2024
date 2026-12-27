# joint fit : camera (principal point fixed or free) + disc + ring handle on the 893 px catalogue photo
import numpy as np, sys
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
from scipy.spatial import cKDTree
L=300.
F=[(( 0,0,130),(646,210.5)),((0,L,130),(126,55)),((-34.6,0,82.0),(597,341)),((-51.5,0,53.7),(568,420)),
   ((-34.6,L,82.0),(89.5,147)),((-51.5,L,53.7),(73,200.5)),((34.6,0,82.0),(677,292)),((-77.5,0,10),(522.5,544)),
   ((-77.5,L,10),(42,283)),((-68,0,0),(533,557.5)),((-68,L,0),(50,299)),((-12.8,L,123),(112,66))]
P=np.array([f[0] for f in F],float); U=np.array([f[1] for f in F],float)
def proj(Q,p):
    R=Rot.from_rotvec(p[3:6]).as_matrix(); q=(R@np.atleast_2d(Q).T).T+p[6:9]
    return np.c_[p[1]+p[0]*q[:,0]/q[:,2], p[2]+p[0]*q[:,1]/q[:,2]], q[:,2]
outer=np.array([(592,470),(600,490),(620,510),(650,528),(680,537),(710,540.5),(745,538),(780,527),(805,507),(825,484),(845,455),(857,425),(853,403),(838,385),(815,372),(785,362),(755,356.5),(725,356),(700,360)],float)
inner=np.array([(620,452),(622,462),(640,480),(665,495),(690,504),(715,506),(745,500),(770,488),(790,468),(810,446),(828,426),(826,416),(810,404),(790,394),(765,386),(740,381),(715,381),(700,385),(680,395),(660,408),(640,424),(625,440)],float)
disc=np.array([(594,430),(592,440),(594,420),(597,408),(602,394),(608,381),(617,366),(627,353),(638,341),(649,331)],float)   # rim against the rubber
disco=np.array([(666,327),(671,331),(673,338),(674,346)],float)  # outer rim, right side
def ringpts(a,b,rc,n=400):
    # centre line : rounded rectangle, a along limb (total), b outward (total), rc corner radius
    rc=min(rc,a/2-1e-3,b/2-1e-3); pts=[]
    def arc(cx,cy,t0,t1): t=np.linspace(t0,t1,40); return np.c_[cx+rc*np.cos(t),cy+rc*np.sin(t)]
    A=[np.c_[np.linspace(-a/2+rc,a/2-rc,60),np.zeros(60)],arc(a/2-rc,rc,-np.pi/2,0),np.c_[np.full(30,a/2),np.linspace(rc,b-rc,30)],arc(a/2-rc,b-rc,0,np.pi/2),
       np.c_[np.linspace(a/2-rc,-a/2+rc,60),np.full(60,b)],arc(-a/2+rc,b-rc,np.pi/2,np.pi),np.c_[np.full(30,-a/2),np.linspace(b-rc,rc,30)],arc(-a/2+rc,rc,np.pi,1.5*np.pi)]
    return np.vstack(A)
def model(p,q):
    # q : xd,zd (rod axis), rd disc radius, th disc thickness, phi (rotation of ring about rod), a,b,rc,r, tilt offset along limb
    xd,zd,rd,th,phi,a,b,rc,r,s0=q
    c=ringpts(a,b,rc); X=np.c_[xd+(c[:,0]+s0)*np.cos(phi), -(th+r)-c[:,1], zd+(c[:,0]+s0)*np.sin(phi)]
    u,z=proj(X,p); t=np.roll(u,-1,0)-np.roll(u,1,0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; n=np.c_[-t[:,1],t[:,0]]; k=(p[0]*r/z)[:,None]
    e1=u+k*n; e2=u-k*n; cen=u.mean(0)
    o=np.where((np.linalg.norm(e1-cen,axis=1)>np.linalg.norm(e2-cen,axis=1))[:,None],e1,e2); i=np.where((np.linalg.norm(e1-cen,axis=1)>np.linalg.norm(e2-cen,axis=1))[:,None],e2,e1)
    ang=np.linspace(0,2*np.pi,360); d0=np.c_[xd+rd*np.cos(ang),np.zeros(360),zd+rd*np.sin(ang)]; d1=d0.copy(); d1[:,1]=-th
    return o,i,proj(d0,p)[0],proj(d1,p)[0],u
def res(v,ppfree):
    p=v[:9]; q=v[9:]
    e=(proj(P,p)[0]-U).ravel()/1.5
    o,i,d0,d1,u=model(p,q)
    r=[e]
    for obs,m in ((outer,o),(inner,i),(disc,d0),(disco,d1)): r.append(cKDTree(m).query(obs)[0]/1.5)
    r.append([(p[1]-446)/(1. if not ppfree else 150.),(p[2]-308)/(1. if not ppfree else 150.),(q[3]-5)/1.,(q[0])/6.,(q[9])/10.])
    return np.concatenate(r)
p0=np.load(sys.argv[1])
for ppfree in (False,True):
    best=None
    for f0 in (900,1300,2000):
        # camera only first
        def rc(p): return np.concatenate([(proj(P,p)[0]-U).ravel()/1.5,[(p[1]-446)/(1. if not ppfree else 150.),(p[2]-308)/(1. if not ppfree else 150.)]])
        for az in (20,30,45):
            a=np.deg2rad(az); d=f0/2.05; C=np.array([-np.cos(a)*d*.85,-np.sin(a)*d*.85,d*.52+60]); T=np.array([-20,60,60.])
            zc=(T-C)/np.linalg.norm(T-C); xc=np.cross(zc,[0,0,1.]); xc/=np.linalg.norm(xc); yc=np.cross(zc,xc); R=np.stack([xc,yc,zc])
            s=least_squares(rc,np.concatenate([[f0,446,308],Rot.from_matrix(R).as_rotvec(),-R@C]),x_scale='jac',max_nfev=400)
            if s.x[8]>0 and (best is None or s.cost<best.cost): best=s
    p=best.x; e=(proj(P,p)[0]-U); print('--- pp free' if ppfree else '--- pp fixed at the centre','camera only rms',np.sqrt((e**2).mean()).round(2),'f',p[0].round(0),'pp',p[1:3].round(0),'C',(-Rot.from_rotvec(p[3:6]).as_matrix().T@p[6:9]).round(0))
    for q0 in ([0,40,37,5,-0.08,120,60,30,6.2,0],[0,40,30,5,-0.08,150,60,40,6.2,0]):
        s=least_squares(res,np.r_[p,q0],args=(ppfree,),x_scale='jac',max_nfev=800); v=s.x; q=v[9:]
        o,i,d0,d1,u=model(v[:9],q); er=[np.sqrt((cKDTree(m).query(ob)[0]**2).mean()).round(2) for ob,m in ((outer,o),(inner,i),(disc,d0),(disco,d1))]
        print('cost',s.cost.round(2),'f',v[0].round(0),'pp',v[1:3].round(0),'block rms',np.sqrt(((proj(P,v[:9])[0]-U)**2).mean()).round(2),'errors px ring out/in, disc in/out',er)
        print('   rod axis x,z',q[:2].round(1),'disc dia',(2*q[2]).round(1),'thick',q[3].round(1),'ring angle',np.degrees(q[4]).round(1),'ring outside length',(q[5]+2*q[8]).round(1),'outside depth',(q[6]+2*q[8]).round(1),'corner radius centre line',q[7].round(1),'bar dia',(2*q[8]).round(1),'offset',q[9].round(1))
