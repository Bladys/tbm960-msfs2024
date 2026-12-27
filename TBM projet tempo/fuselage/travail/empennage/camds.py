# camds.py : calage de D-FBNV (TBM 940, meme cellule que le 960), cote droit vu d'en dessous ; ecrit camds.npy
import numpy as np
from sansblender import E
import cotes_fuselage as F
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
W0,H0=4032,2688; IN=.0254
der=lambda y,a: np.array([-float(E.x_derive(y,a)),y,a]); z0=lambda y,a: np.array([0,y,a])
def coin(fa):
    y=-22.0
    for _ in range(40): a=float(fa(y)); y=float(E.YB_QUI(a))
    return float(E.X_QUI(y,a)),y,a
AV=coin(E.AV_QUI); AR=coin(E.AR_QUI); xt=float(E.X_BOUT(-388.8))-.3; yt=float(E.y_plan(xt,E.bf_plan(xt),1))
Q=[("BF haut dir",z0(103.65,-400.2),(419.5,391),"R",1.5),("bas corne av",np.array([0,95.5,-369.8]),(658.5,486),"R",2),("boudin haut av",z0(95.6,float(E.ba_derive(95.6))),(727,490),"F",2),("boudin bas av",z0(47.2,float(E.ba_derive(47.2))),(1092,931),"F",2),("boudin bas ar",der(43.3,-314.2),(1054,947),"F",2),("boudin haut ar",der(95.6,float(E.BOUDIN_AR(95.6))),(710,498),"F",2),("coin haut derive",der(94.6,-384.9),(540,481),"F",3),
 ("coin levre derive",der(31.0,-340.46),(814.2,1020.5),"F",1.5),("pied levre derive",der(28.2,-343.96),(782.4,1040.6),"F",2),("haut du cone",z0(23.82,-403.6),(284,1022),"F",2),("quille D av bas",np.array(AV)*[-1,1,1],(1258,1486),"F",3),("quille D ar bas",np.array(AR)*[-1,1,1],(876,1328),"F",3),("quille G av bas",np.array(AV),(1277,1521),"F",3),("quille G ar bas",np.array(AR),(891,1369),"F",3),
 ("bout BF D",np.array([-xt,yt,float(E.bf_plan(xt))]),(332.4,731.8),"D",1.5)]
H=np.array([q[1] for q in Q]); U=np.array([q[2] for q in Q],float); C=np.array([q[3] for q in Q]); SG=np.array([q[4] for q in Q])
def pr(v,P): X=(np.atleast_2d(np.asarray(P,float))-v[4:7])@Rot.from_rotvec(v[1:4]).as_matrix().T; return np.array([W0/2,H0/2])+np.exp(v[0])*1000*X[:,:2]/X[:,2:]
def tous(v):
    Z=H.copy(); Z[C=="R"]=F.applique(F.matrice(*E.AXE_DIR,v[8]),H[C=="R"]); Z[C=="D"]=F.applique(F.matrice(*E.AXE_PROF["D"],v[7]),H[C=="D"]); return pr(v,Z)
c=np.load("../../recherche/empennage/v/cam_ds.npy")
def rot(a):
    yaw,pit,rol=a; f=np.array([-np.cos(pit)*np.cos(yaw),np.cos(pit)*np.sin(yaw),np.sin(pit)]); r=np.cross(f,[0,0,1.0]); r/=np.linalg.norm(r); u=np.cross(r,f); c_,s=np.cos(rol),np.sin(rol); return np.array([c_*r+s*u,-s*r+c_*u,f])
R=rot(c[3:6]); K=np.array([[0,-1,0],[0,0,1],[-1,0,0.]]); RH=np.stack([K@R[0],-(K@R[1]),K@R[2]]); pos=np.array([-c[1]/IN,c[2]*39.8203-.9306*c[0]-58.68,43.25-c[0]/IN]); v0=np.r_[c[6]-np.log(1000),Rot.from_matrix(RH).as_rotvec(),pos,0,0]
if __name__=="__main__":
    print("camera du rapport",c.round(3)); s_=np.r_[.03,.05,.05,.05,200,200,200,4,4]
    r=least_squares(lambda d:(np.r_[((tous(v0+d*s_)-U)/SG[:,None]).ravel(),d*.2]),np.zeros(9),loss="soft_l1"); V=v0+r.x*s_; np.save("camds.npy",V); e=tous(V)-U; print("moyenne",np.abs(e).mean(0).round(2),"f",round(np.exp(V[0])*1000),"pos",V[4:7].round(0),"profondeur %.1f direction %.1f"%tuple(V[7:9]),"delta",r.x.round(2))
    for q,d in zip(Q,e): print("  %-18s"%q[0],d.round(1))
    print("px/in",round(np.exp(V[0])*1000/np.linalg.norm(V[4:7]-np.array([-50,25,-380])),2))
