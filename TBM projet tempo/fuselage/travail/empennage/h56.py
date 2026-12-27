# h56.py : fente de profondeur redressee : x en abscisse, d = a - levre_bas en ordonnee (haut = avant), sur la surface du dessous
import numpy as np
from PIL import Image, ImageDraw
from h55 import *
RGB={k:np.asarray(Image.open(v).convert("RGB")).astype(float) for k,v in SRC.items()}
def redresse(k,s,x0,x1,d0,d1,W,Hh,dy=0,base=None):
    x=np.linspace(x0,x1,W); d=np.linspace(d1,d0,Hh); X,D=np.meshgrid(x,d); base=base or E.levre_bas; uv=C[k](P(X.ravel(),base(X.ravel())+D.ravel(),dy,s)); a=np.stack([map_coordinates(RGB[k][...,c],[uv[:,1],uv[:,0]],order=1) for c in range(3)],1).reshape(Hh,W,3); lo,hi=np.percentile(a,[1,99]); a=np.clip((a-lo)/(hi-lo),0,1)**.75; return Image.fromarray((a*255).astype("uint8"))
def gradue(im,x0,x1,d0,d1,t):
    d=ImageDraw.Draw(im); W,H_=im.size
    for v in range(int(np.ceil(x0)),int(x1)+1):
        u=(v-x0)/(x1-x0)*W
        if v%2==0: d.line([(u,0),(u,5 if v%10 else 12)],fill=(255,0,0))
        if v%10==0: d.text((u+2,0),str(v),fill=(255,0,0))
    for v in np.arange(np.ceil(d0),d1+.01,1):
        w=(d1-v)/(d1-d0)*H_; d.line([(0,w),(W,w)],fill=(255,0,0) if v==0 else (120,60,60)); d.text((2,w),"%g"%v,fill=(255,80,80))
    d.text((W-160,4),t,fill=(255,255,0)); return im
if __name__=="__main__":
    L=[gradue(redresse(k,s,2,92,-3,5,1900,260),2,92,-3,5,"%s %+d"%(k,s)) for k,s in (("p2",1),("bl",1),("bl",-1),("ri",1),("ri",-1))]; o=Image.new("RGB",(1900,265*len(L))); 
    for i,im in enumerate(L): o.paste(im,(0,265*i))
    o.save("ref/r10.jpg",quality=92)
