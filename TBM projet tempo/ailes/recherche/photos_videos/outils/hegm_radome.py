"""radome of the weather radar pod on F-HEGM : outline on the photo -> body of revolution (cylinder of length Lc then half ellipse), axis parallel to the aircraft within a few degrees"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils')
import hegm as G, hegm3 as G3, hegm4 as G4
from hegm import *
from PIL import Image, ImageFilter, ImageDraw
from scipy.spatial import ConvexHull
D='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/'
X=np.load(D+'outils/hegm_cam5.npy'); y,tk,r=G4.split(X); G3.regle(*tk)
P=np.array([(2633,1290),(2467,1297),(2300,1312),(2133,1342),(2000,1383),(1883,1425),(1800,1462),(1717,1508),(1633,1567),(1567,1625),(1517,1692),(1467,1775),(1433,1867),(1413,1967),(1408,2058),(1417,2150),(1442,2242),(1483,2325),(1550,2392),(1633,2458),(1717,2508),(1800,2550),(1883,2580),(1967,2603),(2050,2622),(2133,2633),(2233,2645),(2333,2650),(2467,2647),(2600,2638),(2717,2625)],float)
C0=np.array([2300.,1970.])
im=np.asarray(Image.open(D+'TBM910_F-HEGM_2018-05-28_radome_boudin_cloison_5760.jpg').convert('L').filter(ImageFilter.GaussianBlur(1.0)),float)
def affine(p,h=16):
    n=(p-C0)/np.linalg.norm(p-C0); t=np.arange(-h,h+.1,.5); xs=p[0]+n[0]*t; ys=p[1]+n[1]*t; i=xs.astype(int); j=ys.astype(int); a=xs-i; b=ys-j
    v=(1-b)*((1-a)*im[j,i]+a*im[j,i+1])+b*((1-a)*im[j+1,i]+a*im[j+1,i+1]); g=np.abs(np.gradient(v)); s=g>.45*g.max(); k=np.where(s)[0].max(); return p+n*t[k],g.max()
Q=np.array([affine(p)[0] for p in P]); print('outline px',np.round(Q,0).astype(int).tolist())
def corps(v,ns=60,na=90):   # v = L, Lc, R0, pitch, yaw, arm0, Y0, z0
    L,Lc,R0,pi_,ya,a0,Y0,z0=v; s=np.r_[np.linspace(-.02,Lc,8),Lc+(L-Lc)*np.sin(np.linspace(0,np.pi/2,ns))]; rr=np.where(s<=Lc,R0,R0*np.sqrt(np.clip(1-((s-Lc)/(L-Lc))**2,0,1))); t=np.linspace(0,2*np.pi,na,endpoint=False)
    S,T=np.meshgrid(s,t,indexing='ij'); RR=rr[:,None]; yy=RR*np.sin(T); zz=RR*np.cos(T); return np.c_[(a0-S-zz*np.tan(pi_)).ravel(),(Y0+yy+S*np.tan(ya)).ravel(),(z0+zz-S*np.tan(pi_)).ravel()]
def contour(v):
    q=proj(y,corps(v)); h=q[ConvexHull(q).vertices]; d=h-C0; an=np.arctan2(d[:,1],d[:,0]); o=np.argsort(an); an=an[o]; h=h[o]; dq=Q-C0; aq=np.arctan2(dq[:,1],dq[:,0]); out=[]
    for a_,m in zip(aq,np.hypot(*dq.T)):
        k=np.searchsorted(an,a_)%len(an); p1,p2=h[k-1]-C0,h[k]-C0; u=np.array([np.cos(a_),np.sin(a_)]); M=np.c_[u,p1-p2]; s_,_=np.linalg.solve(M,p1); out.append(s_-m)
    return np.array(out)
def f(v): return np.r_[contour(v)/3.,(v[1]-.05)/.05,(v[2]-.150)/.004,(v[3]-r[5])/np.radians(1.5),v[4]/np.radians(1.5),(v[5]-r[0])/.004,(v[6]-r[1])/.003,(v[7]-r[2])/.003]
b=None
for L0 in (.25,.32,.40):
    q=least_squares(f,np.r_[L0,.05,.150,r[5],0,r[0],r[1],r[2]],x_scale=[.1,.05,.01,.02,.02,.01,.01,.01],loss='soft_l1',max_nfev=100,diff_step=1e-4)
    if b is None or q.cost<b.cost: b=q
v=b.x; print('cost %.1f'%b.cost,'length ring->nose %.3f  cylinder %.3f  radius %.4f  axis pitch %.1f yaw %.1f deg  ring arm %.3f |Y| %.3f z %.3f'%(v[0],v[1],v[2],np.degrees(v[3]),np.degrees(v[4]),*v[5:])); print('nose tip arm %.3f  |Y| %.3f  z rel. quarter chord line %.3f'%(v[5]-v[0],v[6]+v[0]*np.tan(v[4]),v[7]-v[0]*np.tan(v[3])-v[6]*np.tan(np.radians(6.5)))); print('res px',np.round(contour(v),1).tolist())
# lightning strips : start (at screw) and front end, radius taken on the fitted body
def sur_corps(uv):
    c,d=ray(y,[uv]); d=d[0]; best=None
    for t in np.linspace(3.0,4.4,1401):
        p=c+t*d; s=v[5]-p[0]; yy=p[1]-(v[6]+s*np.tan(v[4])); zz=p[2]-(v[7]-s*np.tan(v[3])); rr=v[2] if s<=v[1] else v[2]*np.sqrt(max(0,1-((s-v[1])/(v[0]-v[1]))**2))
        if s<v[0] and np.hypot(yy,zz)<=rr: return s,np.degrees(np.arctan2(yy,zz)),np.hypot(yy,zz)
    return None
for n,uv in {'upper strip front':(1980,1645),'upper strip rear':(3040,1425),'lower strip front':(2057,2333),'lower strip rear':(3155,2378),'screw R1':(3073,1424),'screw R2':(3290,1876),'screw R3':(3184,2377),'radome rear edge at mid height':(3318,1950),'pod white body: crosswise split line top/bottom':(4110,1990)}.items(): print(' ',n,sur_corps(uv) and np.round(sur_corps(uv),3))
