"""official TBM 960 photo (tbm.aero home, 1920x1080): camera on the left lower skin; skin points only (curved skin from ri2.zlow)"""
import numpy as np
from scipy.optimize import least_squares
from ri2 import zlow
W,H=1920,1080
def rot(r):
    a,b,c=r; ca,sa,cb,sb,cc,sc=np.cos(a),np.sin(a),np.cos(b),np.sin(b),np.cos(c),np.sin(c)
    Rx=np.array([[1,0,0],[0,ca,-sa],[0,sa,ca]]);Ry=np.array([[cb,0,sb],[0,1,0],[-sb,0,cb]]);Rz=np.array([[cc,-sc,0],[sc,cc,0],[0,0,1]])
    return Rz@Ry@Rx
def proj(c,P):
    P=np.atleast_2d(P); Q=(P-c[:3])@rot(c[3:6]).T; F=np.exp(c[6]); return np.c_[W/2+F*Q[:,0]/Q[:,2],H/2-F*Q[:,1]/Q[:,2]]
sk=lambda a,y:(a,-y,zlow(a,y))
Q={ # name: (3D, sigma m, px, sigma px)
 "LE root corner":(sk(4.392,.757),(.02,.012,.02),(1501.5,729),1.5),
 "drain root":(sk(4.662,.817),(.012,.012,.012),(1555.5,753),1.0),
 "round panel 1":(sk(4.583,1.071),(.012,.012,.015),(1612,734),1.5),
 "crescent fwd tip":(sk(4.849,.926),(.02,.02,.012),(1611.5,759.5),.8),
 "crescent aft tip":(sk(5.240,.880),(.03,.03,.015),(1652,788),1.0),
 "flap fairing tip":((5.303,-.803,.955),(.02,.02,.02),(1638,796),2),
 "leg door inner fwd corner":(sk(4.947,1.281),(.02,.02,.015),(1726,754.5),.8),
 "leg door inner aft corner":(sk(5.319,1.279),(.02,.02,.015),(1774,776.5),1.5),
 "nose tip":((.564,0,1.493),(.03,.02,.03),(676,425),6),
}
K=list(Q); PR=np.array([Q[k][0] for k in K]); SG=np.array([Q[k][1] for k in K]); UV=np.array([Q[k][2] for k in K],float); PS=np.array([Q[k][3] for k in K])
def res(x):
    c=x[:7]; X=x[7:].reshape(-1,3); return np.r_[((X-PR)/SG).ravel(),((proj(c,X)-UV)/PS[:,None]).ravel()]
best=None
def look(eye,tgt,up=(0,0,1)):
    f=np.array(tgt,float)-eye; f/=np.linalg.norm(f); r=np.cross(f,up); r/=np.linalg.norm(r); u=np.cross(r,f); M=np.array([r,u,f])
    b=-np.arcsin(M[2,0]); a=np.arctan2(M[2,1],M[2,2]); c=np.arctan2(M[1,0],M[0,0]); return [a,b,c]
rng=np.random.default_rng(1)
for ex in (-3,-8,-15):
    for ey in (-1,-4,-8,-14):
        for ez in (-1,-3,-7):
            eye=np.array([ex,ey,ez],float)
            for F in (3000,6000):
                x0=np.r_[eye,look(eye,(5,-1,1)),np.log(F),PR.ravel()]
                try: s=least_squares(res,x0,x_scale=np.maximum(np.abs(x0),.05),max_nfev=400)
                except Exception: continue
                if best is None or s.cost<best.cost: best=s
cam=best.x[:7]; X=best.x[7:].reshape(-1,3)
def ray(uv):
    F=np.exp(cam[6]); d=np.array([(uv[0]-W/2)/F,-(uv[1]-H/2)/F,1.0]); return cam[:3],d@rot(cam[3:6])
def hitl(uv):
    P,d=ray(uv); t=0
    f=lambda t:(P+t*d)[2]-zlow((P+t*d)[0],abs((P+t*d)[1]))
    z0=(1.0-P[2])/d[2]; t=z0
    for _ in range(40):
        h=1e-4*abs(t); g=(f(t+h)-f(t-h))/(2*h); t-=f(t)/g
    return P+t*d
if __name__=="__main__":
    print("chi2 %.1f"%(2*best.cost),"cam",np.round(cam[:3],1),"angles",np.round(np.degrees(cam[3:6]),1),"F",round(np.exp(cam[6])))
    for k,q,p0,a,u in zip(K,X,PR,proj(cam,X),UV): print("  %-26s arm %.3f y %.3f z %.3f shift mm %s px %s"%(k,*q,np.round(1000*(q-p0),0),np.round(a-u,1)))
    for n,uv in [("round panel 1 left",(1587,734)),("round panel 1 right",(1637,733)),("round panel 1 top",(1613,726)),("round panel 2 left",(1705.5,715)),("round panel 2 top",(1728,707)),("round panel 3 left",(1829,694)),("round panel 3 top",(1853,688)),("aft row panel top",(1903,715)),
        ("pocket fwd arc end",(1714,755)),("leg door fwd edge",(1745,751)),("leg door fwd edge",(1768,749)),("leg door fwd edge",(1800,744)),("leg door fwd edge",(1820,741.5)),("kink",(1848,739.5)),("S oblique",(1860,732.5)),("S oblique end",(1878,719.5)),
        ("bright line inboard end",(1690,775)),("bright line",(1700,774.5)),("bright line",(1720,771)),("bright line outboard end",(1737,769)),("small highlight",(1767,774)),
        ("crescent outer 1",(1605,762)),("crescent outer 2",(1597,766.5)),("crescent outer 3",(1593.5,771)),("crescent outer 4",(1593.5,776)),("crescent lip 5",(1602,781)),("crescent lip 6",(1611,787)),("crescent lip 7",(1630,788.5)),
        ("slot in lip",(1595,777.5)),("slot in lip",(1606,782.5)),("screw/hole in wall",(1616,783)),("root seam",(1570,773)),("root seam",(1600,786)),("rear skin joint",(1780,786)),("rear skin joint",(1840,779)),("rear skin joint",(1910,768.5))]:
        q=hitl(uv); print("  %-26s %s -> arm %.3f |y| %.3f z %.3f | a %.1f x %.1f"%(n,uv,q[0],-q[1],q[2],43.25-q[0]/.0254,-q[1]/.0254))
