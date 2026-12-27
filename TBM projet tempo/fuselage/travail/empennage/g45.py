import json, numpy as np
from scipy.spatial.transform import Rotation as Rot
v=np.load("cam45.npy"); J=json.load(open("cams.json"))
J["cameras"]["g45"]=dict(f=float(np.exp(v[0])*1000),R=Rot.from_rotvec(v[1:4]).as_matrix().tolist(),pos=v[4:7].tolist(),k1=0,w=736,h=302)
et="direction:-6,profondeur:%.1f,tab_dir:0,tab_prof:5"%v[7]
F=lambda x0,y0,w,h,l: dict(photo="g45",x0=x0,y0=y0,w=w,h=h,centre=[0,20,-390],large=l,etat=et)
J["vues"].update(g45_tout=F(0,0,736,302,40),g45_cone=F(300,60,160,242,10),g45_g=F(80,130,255,170,15),g45_d=F(425,130,255,170,15),g45_feu=F(350,150,56,58,3),g45_pied=F(300,150,60,90,5))
json.dump(J,open("cams.json","w"))
