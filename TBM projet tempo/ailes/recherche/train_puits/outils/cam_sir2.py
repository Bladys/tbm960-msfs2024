"""official TBM 960 photo (https://www.tbm.aero/medias_front/common/home/tbm-960.jpg, 1920x1080): physical camera"""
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
Q={
 "nose tip":((.567,0,1.493),(.015,.01,.015),(671.5,365.5),1.5),
 "windshield notch L":((3.769,-.667,1.824),(.03,.03,.03),(1401,469),3),
 "cockpit vertex L":((4.036,-.655,1.912),(.03,.03,.03),(1441,461),3),
 "VF L front bottom":((8.194,-.209,1.097),(.03,.02,.02),(1851,897),2),
 "VF R front bottom":((8.194,.209,1.097),(.03,.02,.02),(1747,898),2),
 "LE root corner":(sk(4.392,.757),(.015,.015,.015),(1501.5,729),1.2),
 "drain root L":(sk(4.662,.817),(.012,.012,.012),(1555.5,753),1.0),
 "drain root R":((4.662,.817,zlow(4.662,.817)),(.012,.012,.012),(1142,770.5),1.5),
 "drain out R":((5.262,2.097,zlow(5.262,2.097)),(.012,.012,.015),(929,776.5),1.5),
 "flap fairing tip":((5.303,-.803,.955),(.02,.02,.02),(1638,796),2),
}
K=list(Q); PR=np.array([Q[k][0] for k in K]); SG=np.array([Q[k][1] for k in K]); UV=np.array([Q[k][2] for k in K],float); PS=np.array([Q[k][3] for k in K])
def res(x):
    c=x[:7]; X=x[7:].reshape(-1,3); return np.r_[((X-PR)/SG).ravel(),((proj(c,X)-UV)/PS[:,None]).ravel()]
def look(eye,tgt,roll):
    # physical camera with the convention used here: depth Q[2] is negative in front of the camera
    f=np.array(tgt,float)-eye; f/=np.linalg.norm(f); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,f)
    r2=r*np.cos(roll)+u*np.sin(roll); u2=-r*np.sin(roll)+u*np.cos(roll)
    M=np.array([-r2,-u2,-f]); assert np.linalg.det(M)>0
    b=-np.arcsin(M[2,0]); a=np.arctan2(M[2,1],M[2,2]); c=np.arctan2(M[1,0],M[0,0]); return [a,b,c]
def solve():
    sols=[]
    for ex in (-4,-10,-20):
        for ey in (-3,-8,-16):
            for ez in (-2,-6,-12):
                for roll in (0,.6,-.6):
                    eye=np.array([ex,ey,ez],float); d=np.linalg.norm(eye-np.array([4,0,1.3]))
                    x0=np.r_[eye,look(eye,(4,0,1.3),roll),np.log(180*d),PR.ravel()]
                    try: s=least_squares(res,x0,x_scale=np.maximum(np.abs(x0),.05),max_nfev=300)
                    except Exception: continue
                    dep=(PR-s.x[:3])@rot(s.x[3:6]).T
                    if (dep[:,2]<0).all(): sols.append((2*s.cost,s.x))
    sols.sort(key=lambda t:t[0]); return sols
import os
if os.path.exists("cam_sir2.npy") and __name__!="__main__": x=np.load("cam_sir2.npy")
else:
    S=solve(); print([ (round(a,1),np.round(b[:3],1).tolist(),round(float(np.exp(b[6])))) for a,b in S[:6]]); x=S[0][1]; np.save("cam_sir2.npy",x)
cam=x[:7]; X=x[7:].reshape(-1,3)
def ray(uv):
    F=np.exp(cam[6]); d=np.array([(uv[0]-W/2)/F,-(uv[1]-H/2)/F,1.0]); return cam[:3],d@rot(cam[3:6])
def hits(uv):
    P,d=ray(uv); t=(1.0-P[2])/d[2]; f=lambda t:(P+t*d)[2]-zlow((P+t*d)[0],abs((P+t*d)[1]))
    for _ in range(60):
        h=1e-5*abs(t); g=(f(t+h)-f(t-h))/(2*h); t-=.8*f(t)/g
    return P+t*d
if __name__=="__main__":
    for k,q,p0,a,u in zip(K,X,PR,proj(cam,X),UV): print("  %-26s arm %.3f y %.3f z %.3f shift mm %s px %s"%(k,*q,np.round(1000*(q-p0),0),np.round(a-u,1)))
    L=[("round panel 1 left",(1587,734)),("round panel 1 right",(1637,733)),("round panel 1 top",(1613,726)),("round panel 2 left",(1705.5,715)),("round panel 2 top",(1728,707)),("round panel 3 left",(1829,694)),("round panel 3 top",(1853,688)),("aft row panel top",(1903,715)),
        ("pocket fwd arc end",(1714,755)),("leg door inner fwd corner",(1726,754.5)),("leg door inner edge mid",(1750,766)),("leg door inner aft corner",(1774,776.5)),("leg door fwd edge",(1745,751)),("leg door fwd edge",(1768,749)),("leg door fwd edge",(1800,744)),("leg door fwd edge",(1820,741.5)),("kink",(1848,739.5)),("S oblique",(1860,732.5)),("S oblique end",(1878,719.5)),
        ("bright line inboard end",(1690,775)),("bright line",(1700,774.5)),("bright line",(1720,771)),("bright line outboard end",(1737,769)),("small highlight",(1767,774)),
        ("crescent fwd tip",(1611.5,759.5)),("crescent edge mid",(1630,773)),("crescent aft tip",(1652,788)),("crescent outer 1",(1605,762)),("crescent outer 2",(1597,766.5)),("crescent outer 3",(1593.5,771)),("crescent outer 4",(1593.5,776)),("crescent lip 5",(1602,781)),("crescent lip 6",(1611,787)),("crescent lip 7",(1630,788.5)),
        ("slot in lip",(1595,777.5)),("slot in lip",(1606,782.5)),("screw/hole in wall",(1616,783)),("root seam",(1570,773)),("root seam",(1600,786)),("rear skin joint",(1780,786)),("rear skin joint",(1840,779)),("rear skin joint",(1910,768.5))]
    for n,uv in L:
        q=hits(uv); print("  %-26s %s -> arm %.3f |y| %.3f z %.3f | a %.1f x %.1f"%(n,uv,q[0],-q[1],q[2],43.25-q[0]/.0254,-q[1]/.0254))
