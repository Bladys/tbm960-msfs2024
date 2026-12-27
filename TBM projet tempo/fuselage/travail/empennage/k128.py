# k128.py vue [g=.8] [larg=1500] : photo au-dessus, rendu au-dessous, mêmes graduations en pixels de la photo -> ref/q5.jpg
import sys, json, numpy as np
from k39 import SRC
from PIL import Image, ImageDraw
A=[a for a in sys.argv[1:] if "=" not in a]; O=dict(a.split("=") for a in sys.argv[1:] if "=" in a); W=int(O.get("larg",1500)); g=float(O.get("g",.8)); J=json.load(open("cams.json"))["vues"]; L=[]
for v in A:
    q=J[v]; H=int(W*q["h"]/q["w"]); a=np.asarray(Image.open("../../recherche/empennage/photos/"+SRC[q["photo"]]).convert("RGB").transform((W,H),Image.EXTENT,(q["x0"],q["y0"],q["x0"]+q["w"],q["y0"]+q["h"]),Image.BICUBIC)).astype(float); lo,hi=np.percentile(a,[.5,99.5]); a=Image.fromarray((255*np.clip((a-lo)/(hi-lo),0,1)**g).astype(np.uint8)); r=Image.open("vues/r_%s.png"%v).convert("RGB").resize((W,H),Image.LANCZOS); s=W/q["w"]; p=next(k for k in (5,10,20,50,100) if k*s>45)
    for i in (a,r):
        d=ImageDraw.Draw(i)
        for u in range(int(q["x0"]//p+1)*p,q["x0"]+q["w"],p): d.line([((u-q["x0"])*s,0),((u-q["x0"])*s,10)],fill=(255,0,0),width=2); d.text(((u-q["x0"])*s+3,3),str(u),fill=(255,0,0))
        for u in range(int(q["y0"]//p+1)*p,q["y0"]+q["h"],p): d.line([(0,(u-q["y0"])*s),(10,(u-q["y0"])*s)],fill=(0,220,0),width=2); d.text((12,(u-q["y0"])*s-5),str(u),fill=(0,160,0))
        L.append(i)
o=Image.new("RGB",(W,sum(i.height+4 for i in L))); y=0
for i in L: o.paste(i,(0,y)); y+=i.height+4
o.save("ref/q5.jpg",quality=92); print(o.size)
