"""ajoute mes deux vues de face calees a la liste commune (copie locale) et decoupe leurs images"""
import sys, json, numpy as np
B="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"; sys.path[:0]=[B+"src"]
import surface_fuselage as S
from scipy.spatial.transform import Rotation as Rot
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
PH=json.load(open(B+"src/photos_fus.json",encoding="utf8")); print(list(PH["vues"])[:40]); print({k:v for k,v in PH["vues"].items() if k in("kt_av","hf_av","pg_vitre")}); print(list(PH["cameras"]), {k:(v if k!="R" else "...") for k,v in list(PH["cameras"].values())[0].items()})
J=json.load(open("cam_front2.json")); WW=dict(a960=(5464,3643),a980=(4000,2250)); FI=dict(a960=B+"recherche/structure/img/aopa_960_01.jpg",a980=B+"recherche/structure/img/aopa_980_3.jpg")
P=np.concatenate([S.toit(np.linspace(-20,20,9),np.full(9,a)) for a in (-92,-100,-120,-130)]+[S.flanc(np.array([10.,20.,28.]),np.array([-110.,-120.,-135.]),c) for c in (1,-1)])
import os; os.makedirs("vues",exist_ok=True)
for n,v in J.items():
    v=np.array(v); R=Rot.from_rotvec(v[1:4]).as_matrix(); f=float(np.exp(v[0])*1000); w,h=WW[n]; Xc=R@(P-v[4:7]).T; p=np.stack([w/2+f*Xc[0]/Xc[2],h/2+f*Xc[1]/Xc[2]],1); a,b=p.min(0)-60,p.max(0)+60; a=np.floor(a); b=np.ceil(b)
    PH["cameras"][n]=dict(R=R.tolist(),pos=v[4:7].tolist(),f=f,w=w,h=h); PH["vues"][n+"_pb"]=dict(photo=n,x0=float(a[0]),y0=float(a[1]),w=float(b[0]-a[0]),h=float(b[1]-a[1]),centre=[0,25,-112],large=60.0,etat="")
    im=Image.open(FI[n]).convert("RGB").crop((int(a[0]),int(a[1]),int(b[0]),int(b[1]))); im=im.resize((1200,int(1200*im.height/im.width)),Image.LANCZOS); im.save("vues/p_%s_pb.jpg"%n,quality=92); print(n,a,b,im.size)
json.dump(PH,open("photos_vitrage.json","w",encoding="utf8"))
