import numpy as np, json, sys
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
L,W,H=300.,155.,130.
names="A B C D E F G H I J K L M N".split()
near=np.array([(1719,717),(1706,750),(1686,787),(1673,820),(1652,860),(1634,897),(1615,940),(1550,1085),(1527,1130),(1509,1161),(1498,1194),(1480,1222),(1468,1258),(1451,1284)],float)
far =np.array([(665.5,342),(661.5,372),(653.5,407),(645,421),(636,441),(628,468),(625,500),(590.5,602),(580,639),(571,647.5),(566.5,672),(559.5,690),(553,721),(547.5,738)],float)
right=np.array([(1783.5,688),(1793,696),(1789.5,731),(1798.5,739),(1795,772),(1804,785),(1799,815),(1812,893),(1813.5,918),(1818,930),(1818.5,955),(1822,961),(1822.5,984),(1826,992)],float)
base=np.array([(1446,1333.5),(1470,1319),(1500,1296),(1540,1263),(1561,1250),(1600,1219),(1650,1180),(1699,1140),(1761,1094),(1780,1080),(1800,1061)],float)
n=len(names)
def proj(P,p):
    f,cx,cy=p[0],p[1],p[2]; R=Rot.from_rotvec(p[3:6]).as_matrix(); t=p[6:9]
    q=(R@P.T).T+t
    return np.c_[cx+f*q[:,0]/q[:,2], cy+f*q[:,1]/q[:,2]]
def unpack(v):
    return v[:9], v[9:9+n], v[9+n:9+2*n], v[9+2*n:]
# world: x across, y along block (0 near .. L far), z up
def res(v,free=False):
    p,x,z,bx=unpack(v)
    N=np.c_[-x,np.zeros(n),z]; F=np.c_[-x,np.full(n,L),z]; Rg=np.c_[x,np.zeros(n),z]
    r=[(proj(N,p)-near).ravel(),(proj(F,p)-far).ravel(),(proj(Rg,p)-right).ravel()]
    B=np.c_[bx,np.zeros(len(bx)),np.zeros(len(bx))]
    r.append((proj(B,p)-base).ravel())
    # apex tangent (top of near face z=H), extreme corners at |x|=W/2
    r.append(np.array([(p[1]-1000)/150.,(p[2]-1000)/150.]))
    return np.concatenate(r)
# extra scale constraints handled by apex + corner points
apexL=np.array([(1770,654.0)]); cornL=np.array([(1440,1320.0)]); cornR=np.array([(1826,1000.0)])
def res2(v):
    p=v[:9]; extra=v[-4:]
    r=res(v[:-4])
    a=proj(np.array([[extra[0],0,H]]),p)-apexL
    c=proj(np.array([[-W/2,0,extra[1]]]),p)-cornL
    d=proj(np.array([[W/2,0,extra[2]]]),p)-cornR
    # symmetry prior on corner heights
    return np.concatenate([r,a.ravel(),c.ravel(),d.ravel(),[(extra[1]-extra[2])/3.0, extra[0]/3.0, extra[3]*0]])
best=None
xs=np.linspace(14,72,n); zs=np.linspace(118,12,n)
for f0 in (1500,2200,3000,4500):
  for yaw in (-40,-25,-55):
    # initial pose guess: camera looks at the block from the left front, above
    ang=np.deg2rad(yaw)
    # build camera axes: camera position in world
    dist=f0/1100*330
    cam=np.array([-np.cos(np.deg2rad(50))*dist*0.9, -np.sin(np.deg2rad(50))*dist*0.9*0.8, dist*0.55]) if yaw==-40 else np.array([-dist*np.cos(ang)*0.8, dist*np.sin(ang)*0.8, dist*0.6])
    tgt=np.array([-10,120,60.])
    zc=(tgt-cam)/np.linalg.norm(tgt-cam); xc=np.cross(zc,[0,0,1.]); xc/=np.linalg.norm(xc); yc=np.cross(zc,xc)
    R=np.stack([xc,yc,zc]); t=-R@cam
    v0=np.concatenate([[f0,1000,1000],Rot.from_matrix(R).as_rotvec(),t,xs,zs,np.linspace(-70,70,len(base)),[0,15,15,0]])
    try:
        s=least_squares(res2,v0,loss='soft_l1',f_scale=2.0,max_nfev=400,x_scale='jac')
    except Exception as e:
        print('err',e); continue
    if best is None or s.cost<best.cost: best=s
    print(f0,yaw,round(s.cost,2),round(s.x[0]),s.x[1:3].round(1))
v=best.x; p,x,z,bx=unpack(v[:-4])
r=res2(v)
print('rms px',np.sqrt(np.mean(r[:3*2*n]**2)))
print('f',p[0],'pp',p[1:3]); 
R=Rot.from_rotvec(p[3:6]).as_matrix(); cam=-R.T@p[6:9]; print('camera pos mm',cam.round(0))
for i,nm in enumerate(names): print(nm,'x',round(x[i],1),'z',round(z[i],1))
print('extra apex x, corner z',v[-4:-1].round(1)); print('base x',bx.round(1))
np.save(sys.argv[1],v)
