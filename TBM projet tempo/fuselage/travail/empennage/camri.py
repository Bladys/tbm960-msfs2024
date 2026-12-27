# camri.py : calage de la photo RIAT 2019 (TBM 700A n° 125, dessous de la queue) sur mon plan horizontal ; ecrit camri.npy
import numpy as np
from sansblender import E
import cotes_fuselage as F
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
W0,H0=6720,4480
def pl(x,a,c=-1): return np.array([x,float(E.y_plan(abs(x),a,c)),a])
at=lambda x: float(E.ligne_tab_prof(abs(x))); bf=lambda x: float(E.bf_plan(abs(x))); B=E.BIAIS_TAB
xr=lambda x: np.sign(x)*(abs(x)+B*(at(x)-bf(x)))
G,D="G","D"; Q=[]
def tab(s,ea,er,ia,ir):
    c="GD"[s<0]; q=[]
    for n,x,uv,r in (("ext avant",E.XT1,ea,0),("ext arriere",E.XT1,er,1),("int avant",E.XT0,ia,0),("int arriere",E.XT0,ir,1)):
        x=x*s; Q.append(("tab %s %s"%(c,n),pl(xr(x),bf(xr(x))) if r else pl(x,at(x)),uv,c))
tab(1,(4985.3,1832.5),(5006,1831),(5155.1,2135.4),(5219.9,2124.4)); tab(-1,(5329.6,2434.2),(5356.5,2429.7),(5223.2,2257.9),(5282.2,2246.3))
for x,uv in zip((12.23,9.90,7.53,5.16,2.8),((5163.6,2139.3),(5171.2,2152.7),(5178.5,2165.6),(5185.9,2179.6),(5194.2,2193.4))): Q.append(("vis G %.1f"%x,pl(x,at(x)+.45),uv,G))
for x,uv in zip((12.23,9.90,7.53,5.16),((5227.8,2253.1),(5223,2245.3),(5218.2,2237),(5213.9,2229.9))): Q.append(("vis D %.1f"%x,pl(-x,at(x)+.45),uv,D))
for (x,a),u,v in zip(E.VIS_CORNE,((4835.8,1713.7),(4857.9,1707.4),(4881,1701.7),(4904.6,1695.8)),((5307.3,2529.9),(5328.7,2525.8),(5351.6,2521),(5374.4,2516.5))): Q.append(("corne G %.1f"%a,pl(x,a),u,G)); Q.append(("corne D %.1f"%a,pl(-x,a),v,D))
xt=float(E.X_BOUT(-388.8))-.3; Q.append(("bout BF G",np.array([xt,float(E.y_plan(xt,bf(xt),1)),bf(xt)]),(4896.8,1660),G)); Q.append(("bout BF D",np.array([-xt,float(E.y_plan(xt,bf(xt),1)),bf(xt)]),(5402.1,2535.3),D))
H=np.array([q[1] for q in Q]); U=np.array([q[2] for q in Q],float); COTE=np.array([q[3] for q in Q])
def pr(v,P): X=(np.atleast_2d(np.asarray(P,float))-v[4:7])@Rot.from_rotvec(v[1:4]).as_matrix().T; return np.array([W0/2,H0/2])+np.exp(v[0])*1000*X[:,:2]/X[:,2:]
def bouge(P,c,deg): return F.applique(F.matrice(*E.AXE_PROF[c],deg),np.atleast_2d(P))
def tous(v): Z=H.copy(); [Z.__setitem__(COTE==c,bouge(H[COTE==c],c,v[7])) for c in "GD"]; return pr(v,Z)
c=np.load("../../recherche/empennage/v/cam_ri.npy"); IN=.0254
def rot(a):
    yaw,pit,rol=a; f=np.array([-np.cos(pit)*np.cos(yaw),np.cos(pit)*np.sin(yaw),np.sin(pit)]); r=np.cross(f,[0,0,1.0]); r/=np.linalg.norm(r); u=np.cross(r,f); c_,s=np.cos(rol),np.sin(rol); return np.array([c_*r+s*u,-s*r+c_*u,f])
R=rot(c[3:6]); K=np.array([[0,-1,0],[0,0,1],[-1,0,0.]]); RH=np.stack([K@R[0],-(K@R[1]),K@R[2]]); pos=np.array([-c[1]/IN,(c[2]*39.8203-.9306*c[0]-58.68),43.25-c[0]/IN]); v0=np.r_[c[6]-np.log(1000),Rot.from_matrix(RH).as_rotvec(),pos,0]
if __name__=="__main__":
    s_=np.r_[.05,.05,.05,.05,300,300,300,3]
    r=least_squares(lambda d:(np.r_[(tous(v0+d*s_)-U).ravel()/1.5,d*.15]),np.zeros(8),loss="soft_l1"); V=v0+r.x*s_; np.save("camri.npy",V); e=tous(V)-U; print("moyenne",np.abs(e).mean(0).round(2),"f",round(np.exp(V[0])*1000),"pos",V[4:7].round(0),"profondeur %.1f"%V[7],"delta",r.x.round(2))
    for q,d in zip(Q,e): print("  %-18s"%q[0],d.round(1))
    print("distance",round(np.linalg.norm(V[4:7]-H.mean(0))),"px/in",round(np.exp(V[0])*1000/np.linalg.norm(V[4:7]-H.mean(0)),2))
