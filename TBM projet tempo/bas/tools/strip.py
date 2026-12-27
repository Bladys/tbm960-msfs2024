import sys
import numpy as np
from PIL import Image,ImageDraw
out=sys.argv[1]; W=int(sys.argv[2]); L=[]; import os; G=float(os.environ.get("G","0.6"))
for spec in sys.argv[3:]:
    p,_,c=spec.rpartition('@'); x,y,w,h=[int(v) for v in c.split(',')]
    a=np.asarray(Image.open(p).convert('RGB').crop((x,y,x+w,y+h))).astype(float)
    lo,hi=np.percentile(a,1),np.percentile(a,99); a=np.clip((a-lo)/(hi-lo),0,1)**G*255
    im=Image.fromarray(a.astype(np.uint8)); s=W/w; im=im.resize((W,int(h*s)),Image.LANCZOS); d=ImageDraw.Draw(im)
    for k in range(0,w,20):
        X=int(k*s); d.line((X,0,X,14 if k%100 else 26),fill=(255,60,60),width=1)
        if k%100==0: d.text((X+3,14),str(x+k),fill=(255,255,0))
    for k in range(0,h,20):
        Y=int(k*s); d.line((0,Y,10 if k%100 else 22,Y),fill=(255,60,60),width=1)
        if k%100==0: d.text((3,Y+2),str(y+k),fill=(255,255,0))
    d.text((60,30),p[-10:-4],fill=(0,255,0)); L.append(im)
o=Image.new('RGB',(W,sum(i.height+8 for i in L)),(255,0,255)); Y=0
for i in L: o.paste(i,(0,Y)); Y+=i.height+8
o.save(out,quality=93); print(o.size)
