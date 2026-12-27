# camds3.py : calage de D-FBNV avec le plan horizontal droit (bords du boudin, bord de fuite, corne) ; camera "ds"
import sys, json, numpy as np
from sansblender import E
import cotes_fuselage as F
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
import camds as D
Z=2.436; zz=lambda u,v:(320+u/Z,720+v/Z)
g=lambda x,a,c: np.array([-x,float(E.y_plan(x,a,c)),a]); be=lambda x: np.array([-x,float(E.yba_plan(x)),float(E.ba_plan(x))]); br=lambda x: g(x,float(E.ba_plan(x))-3.07,-1)
hb=lambda x,a: np.array([-x,float(E.face_prof(x,a,-1)),a])
B=[("boudin D BA int",be(8.3),zz(918,838),"F",2),("boudin D ar int",br(9.98),zz(835,880),"F",2),("boudin D BA ext",be(96.0),zz(683,85),"F",2),("boudin D ar ext",br(96.0),zz(628,108),"F",2.5),
 ("BF racine",np.array([-3.0,float(E.y_plan(3.0,-399.9,1)),-399.95]),(318.2,1051.2),"D",3),("corne int ar",hb(90.08,-367.3),zz(505,185),"D",3),("corne ext ar",hb(95.93,-367.3),zz(497,135),"D",4)]
Q=[q for q in D.Q if q[0] not in ("boudin haut ar","coin haut derive")]+B; Q=[(n,h,u,c,s*(3 if n.startswith("quille G") else 1)) for n,h,u,c,s in Q]
D.Q=Q; D.H=np.array([q[1] for q in Q]); D.U=np.array([q[2] for q in Q],float); D.C=np.array([q[3] for q in Q]); D.SG=np.array([q[4] for q in Q])
v0=np.load("camds2.npy"); v0[7]=0; s_=np.r_[.03,.03,.03,40,40,40,3,4]; g_=lambda d: np.r_[v0[0],v0[1:]+d*s_]
r=least_squares(lambda d:np.r_[((D.tous(g_(d))-D.U)/D.SG[:,None]).ravel(),d[6:]*.2],np.zeros(8),loss="soft_l1"); v=g_(r.x); e=D.tous(v)-D.U
print("cout %.1f"%r.cost,"moyenne",np.abs(e).mean(0).round(2),"pos",v[4:7].round(0),"profondeur %.1f direction %.1f"%tuple(v[7:9]))
for q,d in zip(Q,e): print("  %-18s"%q[0],np.round(q[2],0),d.round(1))
np.save("camds2.npy",v); J=json.load(open("cams.json")); J["cameras"]["ds"]=dict(f=float(np.exp(v[0])*1000),R=Rot.from_rotvec(v[1:4]).as_matrix().tolist(),pos=v[4:7].tolist(),k1=0,w=D.W0,h=D.H0); et="direction:%.1f,profondeur:%.1f"%(v[8],v[7])
for k in J["vues"]:
    if k.startswith("ds_"): J["vues"][k]["etat"]=et
json.dump(J,open("cams.json","w"),indent=1)
