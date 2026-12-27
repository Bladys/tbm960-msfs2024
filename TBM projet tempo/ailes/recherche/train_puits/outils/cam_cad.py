"""Official Daher CAD rendering of the left main gear (actuator upgrade PDF, 1920x1080): camera + actuator geometry"""
import numpy as np, os
from scipy.optimize import least_squares
from ri2 import zlow
W,H=1920,1080
def rot(r):
    a,b,c=r; ca,sa,cb,sb,cc,sc=np.cos(a),np.sin(a),np.cos(b),np.sin(b),np.cos(c),np.sin(c)
    Rx=np.array([[1,0,0],[0,ca,-sa],[0,sa,ca]]);Ry=np.array([[cb,0,sb],[0,1,0],[-sb,0,cb]]);Rz=np.array([[cc,-sc,0],[sc,cc,0],[0,0,1]])
    return Rz@Ry@Rx
def proj(c,P):
    P=np.atleast_2d(P); Q=(P-c[:3])@rot(c[3:6]).T; F=np.exp(c[6]); return np.c_[W/2+F*Q[:,0]/Q[:,2],H/2-F*Q[:,1]/Q[:,2]]
CP=np.array([(707,146),(715,157),(740,166),(780,172),(850,176),(920,175.5),(1010,177),(720,130),(750,116),(800,101.5),(850,92),(900,83),(950,76),(1000,71),(1050,68),(1100,67),(1150,69),(1200,79),(1222,89),(1233,99)],float)
sk=lambda a,y:(a,-y,zlow(a,y))
Q={
 "flap fairing tip":((5.303,-.803,.955),(.03,.02,.02),(627,149),3),
 "junction fwd":(sk(4.949,1.245),(.02,.02,.015),(1236,107),2),
 "junction aft (tooth)":(sk(5.316,1.287),(.02,.02,.015),(1008,185),2),
 "trough fwd edge mid":(sk(4.985,1.46),(.02,.04,.015),(1400,122.5),2),
 "trough outboard end":(sk(4.90,2.03),(.05,.03,.02),(1722,141),4),
 "leg door fwd extreme":((4.822,-2.095,1.047),(.025,.03,.025),(1754,212),3),
 "leg door kink":((5.005,-2.115,.796),(.025,.03,.03),(1629.5,420),4),
 "low door lower fwd corner":((4.993,-2.085,.19),(.03,.03,.04),(1676,908),3),
 "low door fwd extreme":((4.956,-2.095,.35),(.03,.03,.04),(1691,815),3),
}
K=list(Q); PR=np.array([Q[k][0] for k in K]); SG=np.array([Q[k][1] for k in K]); UV=np.array([Q[k][2] for k in K],float); PS=np.array([Q[k][3] for k in K]); n=len(K)
def circ(phi,c=(5.067,1.035,.253)): a=c[0]+c[2]*np.cos(phi); y=c[1]+c[2]*np.sin(phi); return np.array([(p,-q,zlow(p,max(q,.76))) for p,q in zip(a,y)])
def res(x):
    c=x[:7]; X=x[7:7+3*n].reshape(-1,3); phi=x[7+3*n:]
    return np.r_[((X-PR)/SG).ravel(),((proj(c,X)-UV)/PS[:,None]).ravel(),((proj(c,circ(phi))-CP)/3).ravel()]
def look(eye,tgt,roll=0):
    f=np.array(tgt,float)-eye; f/=np.linalg.norm(f); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,f)
    r2=r*np.cos(roll)+u*np.sin(roll); u2=-r*np.sin(roll)+u*np.cos(roll); M=np.array([-r2,-u2,-f])
    return [np.arctan2(M[2,1],M[2,2]),-np.arcsin(M[2,0]),np.arctan2(M[1,0],M[0,0])]
def solve():
    best=None
    for ex in (5.5,6.5,8,10):
        for ey in (.5,0,-.5,1.5):
            for ez in (.4,.7,.0):
                eye=np.array([ex,ey,ez]); d=np.linalg.norm(eye-np.array([5.1,-1.5,.8]))
                c0=np.r_[eye,look(eye,(5.1,-1.45,.75)),np.log(900*d/1.0*.9)]
                # initial phi from nearest projection
                g=np.linspace(-np.pi,np.pi,181); P=proj(c0,circ(g)); phi0=np.array([g[np.argmin(np.hypot(*(P-p).T))] for p in CP])
                x0=np.r_[c0,PR.ravel(),phi0]
                try: s=least_squares(res,x0,x_scale=np.maximum(np.abs(x0),.05),max_nfev=300)
                except Exception: continue
                dep=((PR-s.x[:3])@rot(s.x[3:6]).T)[:,2]
                if (dep<0).all() and (best is None or s.cost<best.cost): best=s; print(eye,"chi2 %.1f"%(2*s.cost),np.round(s.x[:3],2),"F",round(float(np.exp(s.x[6]))))
    return best
if __name__!="__main__" and os.path.exists("cam_cad.npy"): x=np.load("cam_cad.npy")
else: x=solve().x; np.save("cam_cad.npy",x)
cam=x[:7]; X=x[7:7+3*n].reshape(-1,3); phi=x[7+3*n:]
def ray(uv):
    F=np.exp(cam[6]); d=np.array([(uv[0]-W/2)/F,-(uv[1]-H/2)/F,1.0]); return cam[:3],-(d@rot(cam[3:6]))
def onarm(uv,a): P,d=ray(uv); t=(a-P[0])/d[0]; return P+t*d
def ony(uv,y): P,d=ray(uv); t=(-y-P[1])/d[1]; return P+t*d
if __name__=="__main__":
    print("cam",np.round(cam[:3],3),"angles",np.round(np.degrees(cam[3:6]),1),"F",round(float(np.exp(cam[6]))),"view dir",np.round(ray((960,540))[1]/np.linalg.norm(ray((960,540))[1]),3))
    for k,q,p0,a,u in zip(K,X,PR,proj(cam,X),UV): print("  %-26s arm %.3f y %.3f z %.3f shift mm %s px %s"%(k,*q,np.round(1000*(q-p0),0),np.round(a-u,1)))
    print("  circle residual px",np.round((proj(cam,circ(phi))-CP),1).tolist())
