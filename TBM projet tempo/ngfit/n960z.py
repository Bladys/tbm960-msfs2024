import numpy as np
from lm import least_squares
ez=np.array([0.06,1.0]); ez/=np.linalg.norm(ez)
def leg(s,lam):
    U=np.array([.081,.990]); A=np.array([-.433,.954]); W0=np.array([0,2.315]); L0=np.array([.119,1.682])
    W=W0-s*ez; L=L0-s*ez; m=(U+L)/2; h=np.linalg.norm(L-U)/2; d=(L-U)/np.linalg.norm(L-U); n=np.array([d[1],-d[0]]); ap=m+n*np.sqrt(max(.378**2-h*h,1e-9))
    c,sn=np.cos(lam),np.sin(lam); T=lambda q:np.array([q[0]*c+q[1]*sn,q[0]*sn-q[1]*c])
    return {k:T(q)-T(W) for k,q in dict(hinge=np.zeros(2),up=U,lo=L,apex=ap,aft=A,wheel=W,ax=W-.5*ez).items()}
YL=dict(up=.115,lo=.132,apex=.114,aft=.145,foot=.335)
# observations native 4K px : tyre L,R,top,(bottom), foot, lo, up, apex, aft
F={ '0:03.8':dict(L=1113.6,Rr=1223.9,T=1158.3,B=1266.3,foot=(1187.4,1215.9),lo=(1180.7,1140.8),up=(1192.4,1103.4),apex=(1148.3,1109.7),aft=(1245,1111.5)),
    '0:04.6':dict(L=1096.1,Rr=1212.2,T=1205.6,B=1318.5,foot=(1173.9,1266.8),lo=(1165.8,1187.6),up=(1178,1148.9),apex=(1131.6,1154.7),aft=(1232.9,1157)),
    '0:39.5':dict(L=1097.7,Rr=1212.5,T=1202.4,B=None,foot=(1175.1,1261.8),lo=(1167.5,1183.5),up=(1180,1144.4),apex=(1133.3,1151.1),aft=(1234,1152.9))}
def tyrepts(steer=0,W=.33,D=1.0,rim=.215,n=2.6):
    H=D/2-rim; Rm=D/2-H/2; s=np.linspace(0,2*np.pi,48,endpoint=False); y=W/2*np.sign(np.cos(s))*abs(np.cos(s))**(2/n); r=Rm+H/2*np.sign(np.sin(s))*abs(np.sin(s))**(2/n)
    a=np.linspace(0,2*np.pi,120,endpoint=False); yy=np.repeat(y,120); rr=np.repeat(r,120); aa=np.tile(a,48); return np.c_[rr*np.cos(aa),yy,rr*np.sin(aa)]
TY=tyrepts()
def cam(X,q,dist):
    az,el,ro,sc,u0,v0=q; X=np.atleast_2d(X); ca,sa=np.cos(az),np.sin(az)   # az>0: camera ahead of abeam (left side)
    d=np.array([sa*np.cos(el),ca*np.cos(el),np.sin(el)])   # unit vector to camera
    r=np.array([-ca,sa,0.]); u=np.cross(d,r)*-1; u=u if u[2]>0 else -u
    a,b,c=X@r,X@u,X@d; k=1/(1-c/dist); x,y=a*k,-b*k; cr,sr=np.cos(ro),np.sin(ro); return np.c_[u0+sc*(cr*x-sr*y),v0+sc*(sr*x+cr*y)]
def res(p,dist,full=False):
    s,lam=p[0],p[1]; g=leg(s,lam); out=[];lab=[]
    for i,(t,o) in enumerate(F.items()):
        q=p[2+6*i:8+6*i]
        for k in('up','lo','apex','aft'):
            y=YL[k]; e=cam([g[k][0],y,g[k][1]],q,dist)[0]-np.array(o[k]); out+=list(e/0.8); lab+=[t+' '+k+' u',t+' '+k+' v']
        e=cam([0,YL['foot'],0],q,dist)[0]-np.array(o['foot']); out+=list(e/0.8); lab+=[t+' foot u',t+' foot v']
        T=cam(TY,q,dist); m=TY[:,2]>-.445; out+=[(T[:,0].min()-o['L'])/1.,(T[:,0].max()-o['Rr'])/1.,(T[:,1].min()-o['T'])/1.]; lab+=[t+' tyre L',t+' tyre R',t+' tyre T']
        if o['B']: out.append((T[m][:,1].max()-o['B'])/1.5); lab.append(t+' tyre B')
        out+=[q[1]/.15,q[2]/.03]; lab+=['','']
    return (np.array(out),lab) if full else np.array(out)
for dist in(12,20,40):
    p0=[.33,.2]
    for o in F.values(): p0+=[.4,.02,0,112,(o['L']+o['Rr'])/2,o['T']+56]
    s=least_squares(lambda p:res(p,dist),p0,x_scale=np.r_[.05,.05,np.tile([.1,.05,.02,5,2,2],3)],loss='soft_l1',max_nfev=200)
    p=s.x; g=leg(p[0],p[1]); sd=np.sqrt(np.diag(s.cov))
    print('dist %d D cost %.2f  s=%.3f+-%.3f  lean hinge-axle %.1f+-%.1f deg  strut lean %.1f  chrome %.3f D'%(dist,s.cost,p[0],sd[0],np.degrees(p[1]),np.degrees(sd[1]),np.degrees(p[1])+3.4,.533-p[0]))
    print('   az',[round(float(np.degrees(p[2+6*i])),1) for i in range(3)],'el',[round(float(np.degrees(p[3+6*i])),1) for i in range(3)],'roll',[round(float(np.degrees(p[4+6*i])),1) for i in range(3)],'px/D',[round(float(p[5+6*i]),1) for i in range(3)])
r,lab=res(p,dist,True)
print({l:round(float(v),1) for l,v in zip(lab,r) if l and abs(v)>1.2})
print('heights above ground (add 0.445):',{k:(v+np.array([0,.445])).round(3).tolist() for k,v in g.items()})
print('---- TBM 960 doors')
dist=20
s=least_squares(lambda p:res(p,dist),p0,x_scale=np.r_[.05,.05,np.tile([.1,.05,.02,5,2,2],3)],loss='soft_l1',max_nfev=200); p=s.x
np.save('n960z_p.npy',p)
door={'0:03.8':((1188.3,1068.8),(1146.9,1067.0)),'0:04.6':((1175.3,1113.8),(1133.4,1111.5)),'0:39.5':((1176.0,1109.7),(1133.7,1106.1))}
qs=[p[2+6*i:8+6*i] for i in range(3)]
def dres(v):
    x,y,z=v; o=[]
    for q,(l,r) in zip(qs,door.values()): o+=list(cam([x,y,z],q,dist)[0]-np.array(l))+list(cam([x,-y,z],q,dist)[0]-np.array(r))
    return np.array(o)
d=least_squares(dres,[0.05,.4,1.3],x_scale=[.05,.05,.05]); print('door front lower corners x %.3f y +-%.3f z above ground %.3f'%(d.x[0],d.x[1],d.x[2]+.445),'res px',d.fun.round(1).tolist(),'sd',np.sqrt(np.diag(s.cov))[:0])
# slope of left door lower edge in 0:03.8 : image point far aft (1344,1077.8)
q=qs[0]
for y2 in(d.x[1],d.x[1]+.03):
    b=None
    for sl in np.arange(-2,8,.05):
        # point on edge line whose image u = 1344
        for L in np.arange(.8,2.2,.01):
            X=[d.x[0]-L*np.cos(np.radians(sl)),y2,d.x[2]-L*np.sin(np.radians(sl))]; e=cam(X,q,dist)[0]
            m=np.hypot(e[0]-1344,e[1]-1077.8)
            if b is None or m<b[0]: b=(m,sl,L)
    print('door edge slope (aft end lower) %.2f deg at %.2f D aft, miss %.2f px'%(b[1],b[2],b[0]))
# mm for D=361
print('mm @361: corner x %.0f y %.0f z %.0f'%(d.x[0]*361,d.x[1]*361,(d.x[2]+.445)*361))
