import numpy as np
from scipy.optimize import fsolve
src=open('porte5.py').read(); i=src.index('out={}'); exec(src[:i])
def solve(p,uv,**kn):
    k0='XYZ'.index(list(kn)[0]); v=list(kn.values())[0]; free=[k for k in range(3) if k!=k0]
    def f(s):
        P=np.zeros(3); P[k0]=v; P[free]=s; return P3(p,P[None])[0]-np.array(uv)
    s=fsolve(f,[(6.5,.55,.3)[k] for k in free]); P=np.zeros(3); P[k0]=v; P[free]=s; return P
for nm in ('p_ortho.npy','p_persp.npy'):
    p=np.load(nm).copy()
    if 'ortho' in nm: p[6]=0
    Xf,zt=p[7],p[8]; zs=zt-1.19; Xr=Xf+1.08
    print('=====',nm,'Xf %.3f Xr %.3f zt %.3f zs %.3f'%(Xf,Xr,zt,zs),'skin half width at sill %.3f'%Yc(zs,Xf))
    h1=solve(p,(84.3,237.2),Z=zs); h2=solve(p,(100.0,226.1),Z=zs)
    print(' stair hinges at sill level: fwd',h1.round(3),' aft',h2.round(3),' width over stringers %.3f'%(h2-h1)[0])
    X1,X2=h1[0],h2[0]
    rows=[('fwd stringer bend',(89.2,239.2),X1),('fwd joint upper/lower half',(94.2,250.6),X1),('fwd lower end',(103.0,265.0),X1),
     ('top plate outboard edge fwd',(88.2,237.9),X1),('tread 2 inboard fwd',(95.75,249.7),X1),('tread 2 outboard fwd',(101.4,255.05),X1),('tread 2 outboard aft',(115.4,246.3),X2),('tread 2 inboard aft',(108.2,240.7),X2),
     ('bottom tread inboard fwd',(103.35,268.0),X1),('bottom tread outboard fwd',(113.59,273.38),X1),('bottom tread outboard aft',(127.55,263.97),X2),('bottom tread inboard aft',(118.4,258.2),X2)]
    for n,uv,X in rows:
        P=solve(p,uv,X=X); print('   %-30s'%n,P.round(3),' outboard of skin %.3f  below sill %.3f'%(P[1]-Yc(zs,Xf),zs-P[2]))
    # treads as horizontal planes: solve X,Y for the 4 corners with a common Z -> consistency
    for n,uvs in (('tread 2',[(95.75,249.7),(101.4,255.05),(115.4,246.3),(108.2,240.7)]),('bottom tread',[(103.35,268.0),(113.59,273.38),(127.55,263.97),(118.4,258.2)])):
        for Z in (zs-.2,zs-.4,zs-.45):
            Q=np.array([solve(p,uv,Z=Z) for uv in uvs]); print('   ',n,'if %.2f below sill:'%(zs-Z),'X fwd %.2f %.2f aft %.2f %.2f | Y in %.2f %.2f out %.2f %.2f'%(Q[0,0],Q[1,0],Q[2,0],Q[3,0],Q[0,1],Q[3,1],Q[1,1],Q[2,1]))
    print(' struts etc')
    for n,uv,X in (('fwd pin',(67.9,172.9),Xf+.03),('fwd rod/body joint',(71.9,158.4),Xf+.03),('fwd door end',(77.0,138.5),Xf+.03),('aft pin',(122.9,174.4),Xr-.03),('aft rod/body joint',(118.3,150.1),Xr-.03),('aft door end (hidden by edge)',(114.4,130.0),Xr-.03),
        ('fwd cable low',(75.24,200.2),Xf),('aft cable low',(123.9,178.9),Xr),('tube on frame',(76.1,208.3),Xf),('tube on stairs',(95.6,228.4),(X1+X2)/2)):
        P=solve(p,uv,X=X); print('   %-30s'%n,P.round(3),'below hinge line %.3f'%(zt-P[2]))
