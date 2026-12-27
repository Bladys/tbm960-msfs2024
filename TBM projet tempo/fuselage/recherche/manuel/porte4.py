import numpy as np
src=open('porte.py').read(); a=src.index('# --- fuselage section'); b=src.index('win=None'); exec(src[a:b])
def solve(p,uv,**kn):
    # two unknown coordinates among X,Y,Z ; one known
    e=np.eye(3); o=proj(p,np.zeros((1,3)))[0]; J=np.c_[[proj(p,e[i:i+1])[0]-o for i in range(3)]].T
    i=[k for k in range(3) if 'XYZ'[k] not in kn]; k0=[k for k in range(3) if k not in i][0]; v=kn['XYZ'[k0]]
    s=np.linalg.solve(J[:,i],np.array(uv)-o-J[:,k0]*v); P=np.zeros(3); P[i]=s; P[k0]=v; return P
for nm in ('porte_pa.npy','porte_pb.npy'):
    p=np.load(nm); Xf,zt=p[6],p[7]; zs=zt-1.19; Xr=Xf+1.08
    print('=====',nm,'Xf %.3f Xr %.3f zt %.3f zs %.3f'%(Xf,Xr,zt,zs), 'Y at sill %.3f, Y at top %.3f'%(Yc(zs,Xf),Yc(zt,Xf)))
    h1=solve(p,(84.3,237.2),Z=zs); h2=solve(p,(100.0,226.1),Z=zs)
    print('stair hinges (Z=sill): fwd',h1.round(3),' aft',h2.round(3),' spacing %.3f'%np.hypot(*(h2-h1)[:2]))
    X1,X2=h1[0]+.01,h2[0]-.01
    f=lambda n,uv,X: print('   %-42s'%n,solve(p,uv,X=X).round(3), ' d(hinge) dY %.3f dZ %.3f'%tuple((solve(p,uv,X=X)-(h1 if X==X1 else h2))[1:]))
    f('fwd stringer bend',(89.2,239.2),X1); f('fwd stringer joint to lower half',(94.2,250.6),X1); f('fwd stringer lower end',(103.0,265.0),X1)
    f('top plate outboard fwd',(88.2,237.9),X1); f('tread 2 inboard fwd',(95.75,249.7),X1); f('tread 2 outboard fwd',(101.4,255.05),X1); f('tread 2 outboard aft',(115.4,246.3),X2); f('tread 2 inboard aft',(108.2,240.7),X2)
    f('bottom tread inboard fwd',(103.35,268.0),X1); f('bottom tread outboard fwd',(113.59,273.38),X1); f('bottom tread outboard aft',(127.55,263.97),X2); f('bottom tread inboard aft',(117.2,258.1),X2)
    print('open door:'); 
    top=np.array([Xf,Yc(zt,Xf),zt]); 
    for n,uv,X in (('outboard fwd corner upper skin',(100.6,132.4),Xf),('outboard fwd corner lower edge',(100.35,135.94),Xf),('outboard aft corner',(156.2,109.5),Xr),('outboard aft lower edge',(152.9,114.6),Xr),('fwd top bulge',(77,136.2),Xf)):
        P=solve(p,uv,X=X); dy,dz=P[1]-top[1],P[2]-zt
        print('   %-34s'%n,P.round(3),' chord %.3f  angle above horizontal %.1f'%(np.hypot(dy,dz),np.degrees(np.arctan2(dz,dy))))
    cy,cz=Yc(zs,Xf)-top[1],zs-zt; print('   closed chord %.3f angle %.1f'%(np.hypot(cy,cz),np.degrees(np.arctan2(cz,cy))))
    print('struts:')
    for n,uv,X in (('fwd pin',(67.9,172.9),Xf+.02),('fwd rod/body joint',(71.9,158.4),Xf+.02),('fwd door end',(77.0,138.5),Xf+.02),('aft pin',(122.9,174.4),Xr-.02),('aft rod/body joint',(118.3,150.1),Xr-.02),('aft door end (visible)',(114.4,130.0),Xr-.02),
        ('fwd cable low',(75.24,200.2),Xf),('fwd cable high',(84.99,141.54),Xf+.12),('aft cable low',(123.9,178.9),Xr),('aft cable high',(131.0,123.0),Xr-.12),('tube on frame',(76.1,208.3),Xf),('tube on stairs',(95.6,228.4),(h1[0]+h2[0])/2)):
        P=solve(p,uv,X=X); print('   %-26s'%n,P.round(3),'below hinge %.3f'%(zt-P[2]))
