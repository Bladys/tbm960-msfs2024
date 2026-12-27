import numpy as np
from lm import least_squares
from sfm_core import rot,B
Z=np.load('fa/ba.npz'); cams,f,T=Z['cams'],float(Z['f']),list(Z['T']); p=np.load('fa/al.npz')['p']; wc=np.load('fa/al.npz')['wc']
S=np.exp(p[0]); Ra=rot(p[1:4]); t=p[4:7]
def ray(tm,u,v):
    c=cams[T.index(tm)]; R=rot(c[3:6])@B; d=Ra@(R.T@np.array([(u-1920)/f,(v-1080)/f,1])); return S*(Ra@c[:3])+t, d/np.linalg.norm(d)
def proj(tm,X):
    c=cams[T.index(tm)]; R=rot(c[3:6])@B; x=Ra.T@((np.asarray(X)-t)/S); P=R@(x-c[:3]); return np.array([1920+f*P[0]/P[2],1080+f*P[1]/P[2]])
def dline(A,d,O,r):
    n=np.cross(d,r); return abs((O-A)@n)/np.linalg.norm(n)
# silhouettes of the chrome shaft
sh=[(107.0,1562.5,119.3),(107.0,1648.7,132.0),(107.0,1562.5,199.9),(107.0,1639,198.0),(110.0,1570,106.1),(110.0,1671.2,119.3),(110.0,1573.7,188.6),(110.0,1620.6,186.4),(111.9,1612.5,96.5),(111.9,1705,106.5),(111.9,1617.5,176.5),(111.9,1652.5,175.0)]
def g(q):
    A=np.array([q[0],-.15,q[1]]); d=np.array([q[2],1,q[3]]); d/=np.linalg.norm(d); r=[(dline(A,d,*ray(*o))-q[4])/.0015 for o in sh]; return np.array(r+[q[2]/.08,q[3]/.08])
s=least_squares(g,[-.25,1.94,0,0,.04],x_scale=[.05,.05,.05,.05,.01]); q=s.x; print('shaft axis at y=-.15: x %.3f z %.3f  dir dx/dy %.3f dz/dy %.3f  dia %.3f D'%(q[0],q[1],q[2],q[3],2*q[4]),'res',(s.fun[:12]*.0015).round(4))
print('sd',np.sqrt(np.diag(s.cov)).round(4))
A=np.array([q[0],-.15,q[1]]); d=np.array([q[2],1,q[3]]); d/=np.linalg.norm(d)
def axpos(tm,u,v,r):   # point on the front of a coaxial cylinder of radius r seen at pixel -> axial coordinate (y)
    O,k=ray(tm,u,v); a=k-(k@d)*d; w=(O-A)-((O-A)@d)*d; aa=a@a; bb=2*a@w; cc=w@w-r*r; D=bb*bb-4*aa*cc
    if D<0: return None
    lam=(-bb-np.sqrt(D))/(2*aa); X=O+lam*k; return A[1]+((X-A)@d)*d[1]
# roller radius from top/bottom silhouettes
ro=[(107.0,1387.7,66.4),(107.0,1418.5,243.0),(110.0,1405,66.8),(110.0,1437.6,227.3),(111.9,1460,56.5),(111.9,1485,220.5)]
print('roller radius est',[round(float(dline(A,d,*ray(*o))),4) for o in ro])
rr=float(np.mean([dline(A,d,*ray(*o)) for o in ro])); print('roller dia %.3f D'%(2*rr))
print('roller outboard/inboard edges y:',[ (round(axpos(tm,a,v,rr),3),round(axpos(tm,b,v,rr),3)) for tm,a,b,v in((107.0,1375,1431.3,150),(110.0,1385,1433,150),(111.9,1433,1478,140))])
sp=[(107.0,1452,92),(107.0,1455,223.5),(110.0,1467,211)]
print('olive spacer radius',[round(float(dline(A,d,*ray(*o))),4) for o in sp]); rs=float(np.mean([dline(A,d,*ray(*o)) for o in sp[:2]]))
print('spacer y',[round(axpos(tm,a,v,rs),3) for tm,a,v in((107.0,1444.5,150),(107.0,1460,150))])
wa=[(107.0,1348,113),(107.0,1362,225)]; print('outer washers radius',[round(float(dline(A,d,*ray(*o))),4) for o in wa]); print('washer y',[round(axpos(107.0,a,150,.06),3) for a in(1339.5,1348.5,1351,1357)])
# ear : planes y=const, outer face edge and inner face edge at mid height (front face x unknown): use silhouette of front
for tm,a,b,v in((107.0,1461,1548,150),(110.0,1468,1557,130),(111.9,1507.5,1595,130)): print('ear',tm,'y outer/inner at r=.075',round(axpos(tm,a,v,.075),3),round(axpos(tm,b,v,.075),3))
# lamp ring: plane through screws, fit ellipse extreme points
c0=np.array([-.087,.114,1.808]); n=np.array([.999,-.015,.052]); n/=np.linalg.norm(n)
def onplane(tm,u,v,off=0):
    O,k=ray(tm,u,v); l=((c0+off*n-O)@n)/(k@n); return O+l*k
for tm,L_ in((110.0,((1612,272),(1923,274),(1767.5,100),(1767.5,447))),):
    pts=[onplane(tm,*o) for o in L_]; print('ring outer',[x.round(3) for x in pts],'w %.3f h %.3f centre'%(np.linalg.norm(pts[0]-pts[1]),np.linalg.norm(pts[2]-pts[3])),((pts[0]+pts[1]+pts[2]+pts[3])/4).round(3))
np.savez('fa/shaft.npz',q=q)
# red marks & stops at 110 : place on the collar plane x from hole points
for nm,x,L_ in(('stop right red face',-.13,((1520.6,584),(1531.9,584),(1520.6,623),(1531.9,623),(1557.5,590),(1557.5,628))),('centre block',-.095,((1618.8,579.4),(1663.8,579.4),(1618.8,619.4),(1663.8,619.4),(1618.8,635),(1663.8,635))),('stop left red face',-.138,((1762.5,588),(1779.4,588),(1762.5,629),(1779.4,629),(1752,592),(1752,632)))):
    out=[]
    for o in L_: O,k=ray(110.0,*o); l=(x-O[0])/k[0]; out.append((O+l*k)[1:].round(3).tolist())
    print(nm,'(y,z) at x=%.3f'%x,out)
print('wheel centre',wc.round(3))
