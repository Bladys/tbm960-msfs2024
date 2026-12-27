# tip.py : vues supplementaires (bout du stabilisateur) sous les appareils deja cales ; photo redressee -> ref/p_<vue>.jpg, vue ajoutee a cams.json
import json, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
Image.MAX_IMAGE_PIXELS=None
J=json.load(open("../../src/photos_fus.json",encoding="utf-8")); C=json.load(open("cams.json")); D="../../recherche/empennage/photos/"
FI={"fhahf554":"ebace23_554_960.jpg","n960dh":"N960DH_960.jpg","n961pg":"N961PG_960.jpg","n330kt":"N330KT_960.jpg"}
V={"t_hf":("fhahf554",3480,820,340,170,[92,30,-370]),"t_dh":("n960dh",3560,1070,270,135,[92,30,-370]),"t_pg":("n961pg",340,1620,340,170,[-92,30,-370])}
for v,(c,x0,y0,w,h,ce) in V.items():
    k=J["cameras"][c]; im=Image.open(D+FI[c]).convert("RGB"); assert im.size==(k["w"],k["h"]),(im.size,k["w"]); a=np.asarray(im).astype(float); W=1000; H=int(W*h/w); X,Y=np.meshgrid(x0+(np.arange(W)+.5)*w/W,y0+(np.arange(H)+.5)*h/H); u,t=(X-k["w"]/2)/k["f"],(Y-k["h"]/2)/k["f"]; r=1+k["k1"]*(u*u+t*t); U,T=k["w"]/2+k["f"]*u*r-.5,k["h"]/2+k["f"]*t*r-.5
    Image.fromarray(np.stack([map_coordinates(a[...,i],[T,U],order=3,mode="nearest") for i in range(3)],-1).clip(0,255).astype(np.uint8)).save("ref/p_%s.jpg"%v,quality=92)
    C["cameras"][c]=k; C["vues"][v]=dict(photo=c,x0=x0,y0=y0,w=w,h=h,centre=ce,large=50,etat="profondeur:-10")
json.dump(C,open("cams.json","w"),indent=1)
