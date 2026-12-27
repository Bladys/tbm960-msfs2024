# g26.py : camera et cadrages du 960 vu de dessus et de devant (guide p.26) dans cams.json
import json, numpy as np
from scipy.spatial.transform import Rotation as Rot
J=json.load(open("cams.json")); w=np.load("cam113.npy"); et="direction:0,profondeur:%.1f"%w[7]
J["cameras"]["g26"]=dict(f=float(np.exp(w[0])*1000),R=Rot.from_rotvec(w[1:4]).as_matrix().tolist(),pos=w[4:7].tolist(),k1=0,w=1399,h=1047,pp=[float(w[8]),float(w[9])])
F=lambda x0,y0,w_,h,l,c=(0,40,-370): dict(photo="g26",x0=x0-w[8],y0=y0-w[9],w=w_,h=h,centre=list(c),large=l,etat=et)
J["vues"].update(g26_tout=F(1000,300,330,285,230),g26_g=F(1125,440,200,140,120,(50,25,-375)),g26_d=F(1005,325,120,120,110,(-60,25,-375))); json.dump(J,open("cams.json","w"))
