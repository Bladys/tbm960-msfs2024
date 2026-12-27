import json, sys, numpy as np, glob, os
from unittest.mock import MagicMock
for m in ("bpy","bmesh","mathutils","mathutils.geometry","mathutils.bvhtree","mathutils.kdtree"): sys.modules[m]=MagicMock()
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; sys.path.insert(0,W+"avion/src")
from scipy.optimize import least_squares
import peau_ventre as PV, pieces_train_soute as PS
C=json.load(open(W+"nez3/reuni/cameras.json"))["aopaV"]; R=np.array(C["R"]); t=np.array(C["t"]); f=C["f"]; c=np.array(C["c"])
def proj(X):
    q=np.atleast_2d(X)@R.T+t; return q[:,:2]/q[:,2:]*f+c
peau=lambda x,a: np.array([x, float(PV.y_peau(float(x),float(a))), a])
def inv(p,x0=(10,-89)):
    r=least_squares(lambda v: (proj(peau(*v))-p)[0], x0); return r.x, r.fun
print("centre modele PURGE", PS.PURGE, proj(peau(*PS.PURGE)).round(1)); print("mesure coffre (9.6,-88.05)", proj(peau(9.6,-88.05)).round(1))
f_=[g for g in glob.glob(W+"refs/**/12_ie3knv.jpg",recursive=True)]+[g for g in glob.glob(W+"train/**/12_ie3knv.jpg",recursive=True)]+[g for g in glob.glob(W+"final/**/12_ie3knv.jpg",recursive=True)]; print(f_[:3])
from PIL import Image, ImageDraw
im=Image.open(f_[0]).convert("RGB"); print(im.size)
K=im.size[0]/2360; o=np.array([1684.8,2019.5]); pc=lambda X:(proj(X)-o)*K
b=(380,560,800,900); k=3.0; z=im.crop(b).resize((int((b[2]-b[0])*k),int((b[3]-b[1])*k)),Image.LANCZOS); brut=z.copy(); d=ImageDraw.Draw(z)
def cercle(x,a,r,col):
    T=np.linspace(0,2*np.pi,60); P=pc(np.array([peau(x+r*np.cos(u),a+r*np.sin(u)) for u in T])); d.line([tuple((p-np.array(b[:2]))*k) for p in P],fill=col,width=2)
cercle(*PS.PURGE,.93,(255,60,60)); cercle(9.6,-88.05,.93,(60,220,255))
for x in range(4,16,2): d.line([tuple((q-np.array(b[:2]))*k) for q in pc(np.array([peau(x,a) for a in np.arange(-96,-70,.5)]))],fill=(255,255,0),width=1)
for a in range(-94,-70,2): d.line([tuple((q-np.array(b[:2]))*k) for q in pc(np.array([peau(x,a) for x in np.arange(2,18,.5)]))],fill=(255,255,0) if a%10 else (255,160,0),width=1)
S=Image.new("RGB",(brut.size[0]*2+10,brut.size[1]),(255,255,255)); S.paste(brut,(0,0)); S.paste(z,(brut.size[0]+10,0)); S.save(W+"avion/etq/purge.jpg",quality=92); print(S.size)
