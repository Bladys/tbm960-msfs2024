from arcs import *
import math
E=2*K.R_VERIN/2.95; D=2.95; HAUT=(0,1,0)
def nm(v): v=np.asarray(v,float); return v/np.linalg.norm(v)
def rep(p,z,x=None):
    z=nm(z); x=(0,1,0) if x is None and abs(z[1])<.9 else ((0,0,1) if x is None else x); x=nm(np.asarray(x,float)-(np.asarray(x,float)@z)*z); M=np.eye(4); M[:3,0],M[:3,1],M[:3,2],M[:3,3]=x,np.cross(z,x),z,p; return M
def rz(d): c,s=math.cos(math.radians(d)),math.sin(math.radians(d)); M=np.eye(4); M[:2,:2]=[[c,-s],[s,c]]; return M
V0,V1=np.array(K.VERIN_AR,float),np.array(K.AXE_VERIN,float); MV=rep(V0,V1-V0,HAUT)@np.diag([E,E,E,1]); MB=MV@rz(27); g=lambda M,*p:(M@np.r_[p,1.0])[:3]
MC_AV=MB@rep((.568*D+.24,0,16.98),(1,0,0),(0,0,-1)); MC_AR=MV@rz(-30)@rep((1.72,0,1.43*D),(1,0,0),(0,0,1))
for nom,M,x in (("avant",MC_AV,3.03),("arriere",MC_AR,.92*D+.17)): p=g(M,x,0,.30); print("bout du raccord",nom,np.round(p,2),"px28",np.round(pj(p)[0]),"direction",np.round(nm(g(M,x+1,0,.3)-p),2))
for q in ((1.3,.0,11.6),(1.3,0,9.2),(1.3,-.5,8),(.6,1.0,11),(.3,1.05,9)): p=g(MV,*q); print("MV",q,np.round(p,2),"px",np.round(pj(p)[0]))
for a in (-65.5,-66.3,-67.0): print("a",a,"arc1",[tuple(plan28(u,v,a)[:2]) for u,v in A1],"arc2",[tuple(plan28(u,v,a)[:2]) for u,v in A2])
