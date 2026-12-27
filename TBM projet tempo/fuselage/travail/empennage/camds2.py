# camds2.py : meme calage que camds.py, focale imposee (photo prise vers 200 a 250 m) ; ajoute la camera "ds" et ses vues a cams.json
import sys, json, numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
import camds as D
V=np.load("camds.npy"); F0=float(sys.argv[1]) if len(sys.argv)>1 else 80000.
def poser(V,f):
    v=V.copy(); c=np.array([-45,24,-380.]); R=Rot.from_rotvec(v[1:4]).as_matrix(); X=(c-v[4:7])@R.T; k=f/(np.exp(v[0])*1000); X2=np.array([X[0]*1,X[1]*1,X[2]*k]); v[4:7]=c-X2@R; v[0]=np.log(f/1000); return v
v0=poser(V,F0); s_=np.r_[.03,.03,.03,40,40,40,4,4]; g=lambda d: np.r_[v0[0],v0[1:]+d*s_]
r=least_squares(lambda d:np.r_[((D.tous(g(d))-D.U)/D.SG[:,None]).ravel(),d[6:]*.3],np.zeros(8),loss="soft_l1",x_scale=1.0); v=g(r.x); e=D.tous(v)-D.U
print("f",F0,"cout %.1f"%r.cost,"moyenne",np.abs(e).mean(0).round(2),"pos",v[4:7].round(0),"profondeur %.1f direction %.1f"%tuple(v[7:9]))
for q,d in zip(D.Q,e): print("  %-18s"%q[0],d.round(1))
np.save("camds2.npy",v); J=json.load(open("cams.json")); J["cameras"]["ds"]=dict(f=float(np.exp(v[0])*1000),R=Rot.from_rotvec(v[1:4]).as_matrix().tolist(),pos=v[4:7].tolist(),k1=0,w=D.W0,h=D.H0); et="direction:%.1f,profondeur:%.1f"%(v[8],v[7])
F_=lambda x0,y0,w,h,c,l: dict(photo="ds",x0=x0,y0=y0,w=w,h=h,centre=c,large=l,etat=et)
J["vues"].update(ds_tout=F_(260,360,640,900,[0,40,-370],200),ds_plan=F_(320,720,390,390,[-45,24,-380],80),ds_bout=F_(500,730,130,110,[-90,30,-375],40),ds_pied=F_(560,960,260,160,[-10,24,-365],50)); json.dump(J,open("cams.json","w"),indent=1)
