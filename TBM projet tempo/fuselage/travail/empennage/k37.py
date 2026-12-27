# k37.py : bande de la fente de la profondeur sur N2PD vu de derriere (bl) : redressée le long de la lèvre, avec règle en x
import json,numpy as np
from sansblender import E
from PIL import Image, ImageDraw
J=json.load(open("cams.json")); c=J["cameras"]["bl"]; R=np.array(c["R"]); pos=np.array(c["pos"]); f=c["f"]; print("camera", pos.round(1), f, c["w"], c["h"])
def px(P): X=(np.atleast_2d(P)-pos)@R.T; return np.array([c["w"]/2,c["h"]/2])+f*X[:,:2]/X[:,2:]
I=Image.open("../../recherche/empennage/photos/bl7c0508_orig.jpg").convert("RGB"); print(I.size); k=I.size[0]/c["w"]
A=np.asarray(I).astype(float)
def bande(x0,x1,h0,h1,s,cote=1):
    X=np.linspace(x0,x1,int((x1-x0)*s)); H=np.linspace(h1,h0,int((h1-h0)*s)); z=E.levre_bas(X); yl=E.y_plan(X,z,-1); G=np.array([px(np.stack([cote*X,yl+h,z],1)) for h in H])*k; u=G[...,0]; v=G[...,1]; i=np.clip(u.astype(int),0,I.size[0]-2); j=np.clip(v.astype(int),0,I.size[1]-2); a=(u-i)[...,None]; b=(v-j)[...,None]
    im=(A[j,i]*(1-a)+A[j,i+1]*a)*(1-b)+(A[j+1,i]*(1-a)+A[j+1,i+1]*a)*b; im=255*(im/255)**.6; m=Image.fromarray(im.clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(m)
    for t in range(int(np.ceil(x0)),int(x1)+1): d.line([((t-x0)*s,0),((t-x0)*s,6 if t%5 else 14)],fill=(255,0,0)); (t%5==0) and d.text(((t-x0)*s+2,8),str(t),fill=(255,0,0))
    y0=(h1-0)*s; d.line([(0,y0),(6,y0)],fill=(0,255,0),width=2); return m
L=[bande(2,24,-1.2,2.6,86),bande(22,44,-1.2,2.6,86),bande(2,24,-1.2,2.6,86,-1),bande(22,44,-1.2,2.6,86,-1)]
print("echelle", np.linalg.norm(px([[10,18,-381.7]])-px([[11,18.1,-381.7]]))*k,"px/in")
o=Image.new("RGB",(1900,sum(i.height+6 for i in L))); y=0
for i in L: o.paste(i,(0,y)); y+=i.height+6
o.save("ref/q4.jpg",quality=90); print(o.size)
