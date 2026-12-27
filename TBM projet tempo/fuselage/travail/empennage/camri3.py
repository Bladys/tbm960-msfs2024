import json, numpy as np
from scipy.spatial.transform import Rotation as Rot
V=np.load("camri.npy"); J=json.load(open("cams.json")); J["cameras"]["ri"]=dict(f=float(np.exp(V[0])*1000),R=Rot.from_rotvec(V[1:4]).as_matrix().tolist(),pos=V[4:7].tolist(),k1=0,w=6720,h=4480); e="direction:0,profondeur:%.1f"%V[7]
F_=lambda x0,y0,w,h,c,l: dict(photo="ri",x0=x0,y0=y0,w=w,h=h,centre=c,large=l,etat=e)
J["vues"].update(ri_tout=F_(4300,1380,1140,1290,[0,40,-370],200),ri_dess=F_(4550,1620,700,640,[45,24,-380],80),ri_mil=F_(4860,1900,240,130,[42,24,-385],30),ri_bout=F_(4560,1630,360,240,[90,30,-375],40),ri_cone=F_(4840,2120,480,240,[0,20,-385],50),ri_droit=F_(5080,2240,340,320,[-45,24,-385],50),ri_emp=F_(4980,2080,300,170,[8,20,-388],30))
json.dump(J,open("cams.json","w"),indent=1); print(e)
