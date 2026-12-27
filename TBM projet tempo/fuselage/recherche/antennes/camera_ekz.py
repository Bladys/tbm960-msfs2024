# weak-perspective + mild perspective camera for OE-EKZ from below left (Flickr 54260671392)
# frame: x = official arm (aft), y = left +, z = up, zero on the straight cabin roof line
import numpy as np
from scipy.optimize import least_squares
K=[ # name, x,y,z, u,v, weight
 ('rudder top trailing corner',11.117,0,1.857,875.5,246.5,1),
 ('horn gap front end',10.362,0,1.643,822,246,1),
 ('horn gap rear end',10.71,0,1.643,849.5,255.5,1),
 ('rudder mid hinge notch',10.088,0,0.562,792,317,1),
 ('rudder foot hinge',9.70,0.03,0.012,759.5,349.5,1),
 ('strake rear end root',4.080,0.462,-1.53,359.0,329.5,1),
 ('strake front end root',3.900,0.462,-1.53,346.0,325.5,1),
 ('spinner tip',0.54,0,-1.02,95,232,0.7),
 ('front upper cowl latch',2.155,0.50,-1.09,228.5,253.5,1),
 ('rear upper cowl latch',2.89,0.55,-1.085,283.5,266.0,1),
 ('T key slot',2.53,0.53,-1.095,256.5,260.5,1),
 ('pilot door handle',4.595,0.60,-0.775,405.5,279,1),
 ('letters/static port',9.038,0.45,-0.624,715.5,372.5,1),
]
def R(rx,ry,rz):
    cx,sx,cy,sy,cz,sz=np.cos(rx),np.sin(rx),np.cos(ry),np.sin(ry),np.cos(rz),np.sin(rz)
    return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
def proj(p,X):
    rx,ry,rz,s,u0,v0,k=p
    Q=(R(rx,ry,rz)@(np.asarray(X,float)-np.array([5.9,0,-0.8])).T)
    w=1/(1+k*Q[2]); return np.array([u0+s*Q[0]*w, v0+s*Q[1]*w])
def res(p,D=K):
    r=[]
    for n,x,y,z,u,v,w in D:
        q=proj(p,(x,y,z)); r+= [w*(q[0]-u),w*(q[1]-v)]
    return np.array(r)
best=None
for rx in np.linspace(-np.pi,np.pi,9):
    for rz in (0,0.2,0.4):
        for ry in (-0.4,0,0.4):
            try: s=least_squares(res,[rx,ry,rz,74,480,320,0.0],loss='soft_l1',f_scale=2)
            except Exception: continue
            if best is None or s.cost<best.cost: best=s
p=best.x; print('param',np.round(p,4),'cost',round(best.cost,1))
for (n,x,y,z,u,v,w),(a,b) in zip(K,res(p).reshape(-1,2)): print('  %-28s %6.1f %6.1f'%(n,a,b))
J=lambda X:np.array([(proj(p,np.array(X)+d)-proj(p,np.array(X)-d))/0.2 for d in (np.eye(3)*0.1)])
print('px per metre at belly arm 4: ',np.round(J((3.96,0,-1.6)),1).tolist())
def solve(u,v,z=None,y=None,x0=4,y0=0):
    if z is not None: s=least_squares(lambda q:proj(p,(q[0],q[1],z))-np.array([u,v]),[x0,y0]); return s.x
    s=least_squares(lambda q:proj(p,(q[0],y,q[1]))-np.array([u,v]),[x0,-1.5]); return s.x
print('LEFT XPDR base centre (345.5,336.5) z=-1.60 -> arm,y',np.round(solve(345.5,336.5,z=-1.60),3), ' z=-1.55',np.round(solve(345.5,336.5,z=-1.55),3))
print('LEFT XPDR tip (346.5,342) z=-1.68 -> ',np.round(solve(346.5,342,z=-1.68),3))
print('RIGHT XPDR base (326.5,347.5) z=-1.60 -> ',np.round(solve(326.5,347.5,z=-1.60),3),' z=-1.55',np.round(solve(326.5,347.5,z=-1.55),3))
print('COM3 base (318,340) z=-1.61 -> ',np.round(solve(318,340,z=-1.61),3))
print('RA plate 1 (380,355) z=-1.62 -> ',np.round(solve(380,355,z=-1.62),3),' z=-1.68',np.round(solve(380,355,z=-1.68),3))
print('RA plate 2 (426.5,369) z=-1.62 -> ',np.round(solve(426.5,369,z=-1.62,x0=5.2),3),' z=-1.68',np.round(solve(426.5,369,z=-1.68,x0=5.2),3))
print('DME (485,391) z=-1.62 ->',np.round(solve(485,391,z=-1.62,x0=6),3))
print('TAS low (524,398.5) z=-1.5 ->',np.round(solve(524,398.5,z=-1.5,x0=6.6),3))
print('COM1 root (560,401) z=-1.42 ->',np.round(solve(560,401,z=-1.42,x0=7),3))
print('polished plate (372,320.5) y=0.60 -> arm,z',np.round(solve(372,320.5,y=0.60),3))
