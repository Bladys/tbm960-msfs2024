# pinhole camera for N850BN from below left (Wikimedia TBM-850_N850BN_29sep14_LFBO.jpg, 3764x2541)
# frame: x = official arm (aft), y = left +, z = up, zero on the straight cabin roof line
import numpy as np
from scipy.optimize import least_squares
K=[ # name, x,y,z, u,v, weight
 ('rudder top trailing corner',11.117,0,1.857,3129,1224,1),
 ('horn gap foot front',10.362,0.03,1.643,2968,1190,1),
 ('horn gap rear end',10.71,0.02,1.643,3052,1237,1),
 ('boot upper rear corner',10.22,0.04,1.614,2936,1180,1),
 ('boot lower rear corner',9.02,0.08,0.29,2670,1406,1),
 ('boot lower front corner',8.91,0.03,0.381,2636,1371,1),
 ('rudder mid hinge notch',10.088,0.06,0.562,2903,1453,1),
 ('rudder foot hinge',9.70,0.07,0.012,2817,1571,1),
 ('front upper cowl latch',2.155,0.50,-1.09,1207,921,1),
 ('rear upper cowl latch',2.89,0.55,-1.085,1401,999,1),
 ('teardrop',2.77,0.52,-0.977,1375,954,0.7),
 ('cowl rear line foot',2.985,0.56,-1.141,1426,1030,0.7),
 ('static port',9.038,0.45,-0.624,2724,1628,1),
 ('tail cone end',11.279,0,-0.206,3138,1819,0.3),
]
def R(rx,ry,rz):
    cx,sx,cy,sy,cz,sz=np.cos(rx),np.sin(rx),np.cos(ry),np.sin(ry),np.cos(rz),np.sin(rz)
    return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
C0=np.array([5.9,0,-0.8])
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
    starts=[start] if start is not None else [[rx,ry,rz,270,1950,1350,0.0] for rx in np.linspace(-np.pi,np.pi,13) for rz in (0,0.3,0.6) for ry in (-0.6,-0.2,0.2,0.6)]
    for q in starts:
        try: s=least_squares(res,q,args=(D,),loss='soft_l1',f_scale=6,x_scale=[.1,.1,.1,30,100,100,.01])
        except Exception: continue
        if best is None or s.cost<best.cost: best=s
    return best
if __name__=='__main__':
    b=fit(K); p=b.x; print('param',np.round(p,4),'cost',round(b.cost,1))
    for (n,x,y,z,u,v,w),(a,c) in zip(K,res(p).reshape(-1,2)): print('  %-28s %6.1f %6.1f'%(n,a,c))
    Q=[('RA1 list 4.625',4.625,0,-1.62),('RA2 list 5.228',5.228,0,-1.62),('DME list 6.066',6.066,0,-1.62),('TAS low 6.62',6.62,0,-1.52),('COM1 7.08',7.08,0,-1.45),('storm 7.9',7.9,0,-1.28),('ADF 4.365',4.365,0,-1.65),('XPDR L 3.96',3.96,0.28,-1.60),('XPDR R 3.96',3.96,-0.28,-1.60)]
    for n,x,y,z in Q: print(n,np.round(proj(p,(x,y,z)),0))
    print('depth sign: camera looks along +/-; Q2 of left wing side y=+2:',(R(*p[:3])@np.array([0,2,0]))[2],' below z=-2:',(R(*p[:3])@np.array([0,0,-2]))[2],'k',p[6])
