# k125.py : grand zoom contraste d'une photo : k125.py vue,x0,y0,x1,y1[,g] ... -> ref/q5.jpg (une par rang, 1400 px de large)
import sys, numpy as np
from k39 import SRC
from PIL import Image, ImageDraw
L=[]
for t in sys.argv[1:]:
    t=t.split(","); x0,y0,x1,y1=map(float,t[1:5]); g=float(t[5]) if len(t)>5 else .8; I=Image.open("../../recherche/empennage/photos/"+SRC[t[0]]).convert("RGB"); W=1400; s=W/(x1-x0); H=int((y1-y0)*s); a=np.asarray(I.transform((W,H),Image.EXTENT,(x0,y0,x1,y1),Image.BICUBIC)).astype(float); lo=np.percentile(a,1,axis=(0,1)); hi=np.percentile(a,99,axis=(0,1)); im=Image.fromarray((255*np.clip((a-lo)/(hi-lo),0,1)**g).astype(np.uint8)); d=ImageDraw.Draw(im); p=5 if x1-x0<120 else 10
    for u in range(int(x0//p+1)*p,int(x1)+1,p): X=(u-x0)*s; d.line([(X,0),(X,10)],fill=(255,0,0),width=2); d.text((X+3,2),str(u),fill=(255,0,0))
    for u in range(int(y0//p+1)*p,int(y1)+1,p): Y=(u-y0)*s; d.line([(0,Y),(10,Y)],fill=(0,220,0),width=2); d.text((13,Y-5),str(u),fill=(0,220,0))
    d.text((60,20),t[0],fill=(255,0,255)); L.append(im)
o=Image.new("RGB",(1400,sum(i.height+6 for i in L))); y=0
for i in L: o.paste(i,(0,y)); y+=i.height+6
o.save("ref/q5.jpg",quality=93); print(o.size)
