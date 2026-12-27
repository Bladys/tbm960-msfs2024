# cams.py : ecrit cams.json (cameras BL7C0508 et N90KJ) pour vbl.py
import json, numpy as np
from cambl import *
from scipy.spatial.transform import Rotation as Rot
V=np.load("cambl.npy"); f=float(np.exp(V[0])*1000); R=Rot.from_rotvec(V[1:4]).as_matrix().tolist(); C={"bl":dict(f=f,R=R,pos=V[4:7].tolist(),k1=0,w=5760,h=3840)}
import cam90
v=cam90.V; C["n90"]=dict(f=float(np.exp(v[0])*1000),R=Rot.from_rotvec(v[1:4]).as_matrix().tolist(),pos=v[4:7].tolist(),k1=0,w=2*850*2.775,h=2*363*2.775)
E_="direction:%.1f,profondeur:%.1f"%(V[8],V[7])
F_=lambda ph,x0,y0,w,h,c,l,e=E_: dict(photo=ph,x0=x0,y0=y0,w=w,h=h,centre=c,large=l,etat=e)
VU=dict(bl_pied=F_("bl",3480,1480,520,340,[0,22,-380],30),bl_guig=F_("bl",3000,1540,220,150,[43,23,-388],16),bl_bout=F_("bl",2060,1370,260,180,[92,30,-380],18),bl_ventre=F_("bl",3250,1820,480,460,[0,-8,-310],40),bl_nav=F_("bl",3460,660,420,240,[0,74,-358],26),bl_dir=F_("bl",3480,1000,320,600,[0,42,-370],40),bl_tout=F_("bl",2000,20,3500,2300,[0,40,-370],200),
  n90_queue=F_("n90",0,0,1900,1500,[0,40,-360],140,"profondeur:-10"))
json.dump(dict(cameras=C,vues=VU),open("cams.json","w"),indent=1); print(E_)
