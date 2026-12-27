import numpy as np
from scipy.optimize import least_squares
from ri2 import zlow
fw=np.array([(4.994,.190),(4.973,.235),(4.957,.290),(4.956,.353),(4.966,.396)]); af=np.array([(5.437,.233),(5.446,.280),(5.443,.343),(5.433,.398),(5.415,.444)])
P=np.r_[fw,af]
f=lambda q: np.hypot(P[:,0]-q[0],P[:,1]-q[1])-q[2]
s=least_squares(f,(5.2,.32,.25)); print("low door arc circle deployed: arm %.3f z %.3f r %.3f"%tuple(s.x),"resid mm",np.round(1000*f(s.x),0))
c_d=s.x
# rotation solve
def R(u,t):
    u=u/np.linalg.norm(u); K=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def move(q,X):  # q: y0,z0 at arm 5.06, beta, gamma, theta ; deployed -> closed
    A=np.array([5.06,q[0],q[1]]); u=np.array([1,q[2],q[3]])
    return (np.atleast_2d(X)-A)@R(u,q[4]).T+A
sk=lambda a,y: zlow(a,y)
# deployed material points: arm, |y|, z   (y from triangulation of the plane)
def yp(a,z,y0,ta,tz): return y0+ta*(a-5.2)+tz*(z-.3)
ce=np.array([c_d[0],0,c_d[1]])
def build(p):
    y0,ta,tz=p; g=lambda a,z: (a,yp(a,z,y0,ta,tz),z)
    return np.array([g(c_d[0],c_d[1]), g(4.994,.190), g(5.418,.176), g(5.206,.183)])
def res(v):
    q=v[:5]; p=v[5:8]; D=build(p); C=move(q,D)
    r=[]
    r+= [(C[0,0]-5.066)/.010,(C[0,1]-1.042)/.012]                       # centre -> pocket centre
    r+= [(C[3,1]-.909)/.015]                                           # straight edge mid
    r+= [(C[1,0]-4.852)/.02,(C[1,1]-.927)/.02]                          # fwd corner -> crescent tip
    r+= list((C[:,2]-np.array([sk(a,max(y,.76)) for a,y in C[:,:2]]))/.008) # flush with the skin
    r+= [(p[0]-2.085)/.025,(p[1]+.08)/.05,(p[2]-.14)/.10]                # plane measured
    r+= [(q[1]-1.18)/.10, q[3]/.10]
    return r
best=None
for th in (75,87,95):
    s=least_squares(res,[1.93,1.18,-.12,0,np.radians(th),2.085,-.08,.1]); 
    if best is None or s.cost<best.cost: best=s
    s2=least_squares(res,[1.93,1.18,-.12,0,-np.radians(th),2.085,-.08,.1]); 
    if s2.cost<best.cost: best=s2
v=best.x; J=best.jac; cov=np.linalg.pinv(J.T@J); sd=np.sqrt(np.diag(cov))
print("cost %.2f"%(2*best.cost))
print("leg axis at arm 5.06: |y| %.3f +-%.3f  z %.3f +-%.3f ; dy/darm %.3f +-%.3f ; dz/darm %.3f +-%.3f ; swing %.1f +-%.1f deg"%(v[0],sd[0],v[1],sd[1],v[2],sd[2],v[3],sd[3],np.degrees(v[4]),np.degrees(sd[4])))
print("low door plane deployed y0 %.3f ta %.3f tz %.3f"%tuple(v[5:8]))
D=build(v[5:8]); C=move(v[:5],D)
for n,d,c in zip(("arc centre","fwd corner","aft corner","edge mid"),D,C): print("  %-12s deployed %s -> closed %s  skin z %.3f"%(n,np.round(d,3),np.round(c,3),sk(c[0],max(c[1],.76))))
for a,n in ((4.76,"front spar 25%"),(5.31,"rear spar 59%"),(5.04,"strut")):
    print("  axis at arm %.2f (%s): |y| %.3f z %.3f ; lower skin there z %.3f"%(a,n,v[0]+v[2]*(a-5.06),v[1]+v[3]*(a-5.06),sk(a,v[0]+v[2]*(a-5.06))))
# axle: official track 1.937, wheel centre deployed z from tyre lowest .073+.2286
for z in (.302,):
    W=np.array([5.157,1.937,z]); print("  axle deployed",W,"-> closed",np.round(move(v[:5],W)[0],3))
    W=np.array([5.190,1.937,z]); print("  axle deployed",W,"-> closed",np.round(move(v[:5],W)[0],3))
np.save("axe_jambe.npy",v)
# whole low door outline and the neck to closed position
LO=[("lower fwd corner",4.994,.190),("fwd edge 1",4.973,.235),("fwd edge 2",4.957,.290),("fwd extreme",4.956,.353),("fwd edge at leg door end",4.966,.396),("lower aft corner virt",5.418,.176),("aft edge 1",5.437,.233),("aft extreme",5.446,.280),("aft edge 2",5.443,.343),("aft edge 3",5.433,.398),("aft edge 4",5.415,.444),("aft concave corner",5.381,.488),("neck mid",5.371,.533),("neck top aft",5.365,.581),("neck top at leg door edge",5.333,.584),("screw 1a",5.265,.334),("screw 1b",5.244,.334),("screw 2a",5.129,.335),("screw 2b",5.109,.335),("screw 3a",5.264,.261),("screw 3b",5.245,.263),("screw 4a",5.131,.267),("screw 4b",5.111,.267)]
for n,a,z in LO:
    c=move(v[:5],np.array([a,yp(a,z,*v[5:8]),z]))[0]; print("  %-26s closed arm %.3f |y| %.3f z %.3f | a %.1f x %.1f"%(n,*c,43.25-c[0]/.0254,c[1]/.0254))
