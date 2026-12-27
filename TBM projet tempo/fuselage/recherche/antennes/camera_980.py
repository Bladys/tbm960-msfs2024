# pinhole camera for the TBM 980 in-flight photograph (aeromarkt DAHER-3, 3360x2240), right side seen from above/front
import numpy as np
from scipy.optimize import least_squares
K=[ # name, x,y,z, u,v, weight
 ('rudder top trailing corner',11.117,0,1.857,560.7,397.7,1),
 ('horn gap rear corner',10.71,-0.02,1.643,630.7,463.3,1),
 ('horn gap front',10.362,-0.04,1.643,696,463.3,1),
 ('boot upper front',10.17,0,1.655,730.7,454,1),
 ('boot upper rear',10.22,-0.05,1.614,721.7,469.3,1),
 ('ice detector panel',10.336,-0.055,1.483,706.7,499,1),
 ('rudder mid hinge notch',10.088,-0.05,0.562,804.3,744,1),
 ('rudder foot hinge',9.70,-0.06,0.012,903.3,891.7,1),
 ('boot lower front',8.91,0,0.381,1020,785,1),
 ('boot lower rear',9.02,-0.05,0.29,1003.3,800.7,1),
 ('XPDR base centre',4.905,0,0.0,1811,922,1),
 ('TAS base centre',5.855,0,0.0,1618,915,1),
 ('Iridium',6.48,0,0.01,1495.5,908,1),
 ('COM2 base centre',6.84,0,0.0,1429,908,1),
 ('GPS pair centre',5.20,0,0.015,1751,917,1),
 ('COM2 tip front of tube',6.92,0,0.25,1400,838,0.6),
 ('spinner tip',0.55,0,-1.04,2856.8,1296.2,1),
 ('rear cowl latch',2.8875,-0.55,-1.113,2175.7,1327,1),
 ('front cowl latch',2.2225,-0.50,-1.108,2347.6,1332.4,1),
 ('T slot',2.555,-0.53,-1.12,2258.4,1335.7,1),
 ('ELT triangle',8.812,-0.43,-0.388,1017.3,1021.7,0.7),
 ('static port',9.019,-0.40,-0.643,1002.3,1082.3,0.7),
 ('right data plate',10.008,-0.22,-0.395,854.3,1004.3,0.5),
]
def R(rx,ry,rz):
    cx,sx,cy,sy,cz,sz=np.cos(rx),np.sin(rx),np.cos(ry),np.sin(ry),np.cos(rz),np.sin(rz)
    return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
C0=np.array([5.9,0,-0.5])
def proj(p,X):
    rx,ry,rz,s,u0,v0,k=p
    Q=(R(rx,ry,rz)@(np.asarray(X,float)-C0).T)
    w=1/(1+k*Q[2]); return np.array([u0+s*Q[0]*w, v0+s*Q[1]*w])
def res(p,D=K):
    r=[]
    for n,x,y,z,u,v,w in D:
        q=proj(p,(x,y,z)); r+= [w*(q[0]-u),w*(q[1]-v)]
    return np.array(r)
def fit(D,start=None):
    best=None
    starts=[start] if start is not None else [[rx,ry,rz,260,1600,1050,0.0] for rx in np.linspace(-np.pi,np.pi,13) for rz in (0,3.14,-0.3,2.8) for ry in (-0.8,-0.3,0.3,0.8)]
    for q in starts:
        try: s=least_squares(res,q,args=(D,),loss='soft_l1',f_scale=5,x_scale=[.1,.1,.1,30,100,100,.01])
        except Exception: continue
        if best is None or s.cost<best.cost: best=s
    return best
if __name__=='__main__':
    b=fit(K); p=b.x; print('param',np.round(p,4),'cost',round(b.cost,1))
    for (n,x,y,z,u,v,w),(a,c) in zip(K,res(p).reshape(-1,2)): print('  %-28s %6.1f %6.1f'%(n,a,c))
    J=np.array([(proj(p,np.array((8.13,-0.1,-0.05))+d)-proj(p,np.array((8.13,-0.1,-0.05))-d))/0.1 for d in (np.eye(3)*0.05)])
    print('px per m at ELT for arm,y,z:',np.round(J,1).tolist())
    for arm in (8.095,8.13,8.167):
        s=least_squares(lambda q:proj(p,(arm,q[0],q[1]))-np.array([1154.3,925.7]),[-0.1,-0.05]).x; print('ELT flange: arm %.3f -> y %.3f z %.3f'%(arm,*s))
    for z in (-0.03,-0.06,-0.09):
        s=least_squares(lambda q:proj(p,(q[0],q[1],z))-np.array([1154.3,925.7]),[8.1,-0.1]).x; print('ELT flange: z %.3f -> arm %.3f y %.3f'%(z,*s))
    for nm,u,v,z in (('GPS right (near)',1740,921,0.015),('GPS left (far)',1762,913,0.015),('dorsal nose',1353.9,905.6,0.0),('XPDR low R base',2036.8,1420.5,-1.60),('XPDR low R tip',2036.8,1439.5,-1.68),('COM3 corner',2144.9,1447.6,-1.80),('COM3 rod end',2081,1440.5,-1.80)):
        s=least_squares(lambda q:proj(p,(q[0],q[1],z))-np.array([u,v]),[5,0]).x; print('%-20s z %.2f -> arm %.3f y %+.3f'%(nm,z,*s))
