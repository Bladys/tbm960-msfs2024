# g06.py : vues du 960 vu de dessus (g06) dans cams.json, point principal reporte sur le cadrage
import json, numpy as np
J=json.load(open("cams.json")); c=J["cameras"]["g06"]; w=np.load("cam109.npy"); et="direction:0,profondeur:%.1f"%w[7]
F=lambda x0,y0,w_,h,l: dict(photo="g06",x0=x0-c["pp"][0],y0=y0-c["pp"][1],w=w_,h=h,centre=[0,20,-380],large=l,etat=et)
J["vues"].update(g06_tout=F(720,690,400,190,200)); json.dump(J,open("cams.json","w"))
