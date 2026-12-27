# sup.py vue x0 y0 x1 y1 [g=.75] [larg=900] [seuil=5] : photo avec les contours du rendu par-dessus, photo seule et rendu, meme cadre en pixels de la photo -> ref/t3.jpg
import sys, json, numpy as np
SRC={"nx":"photos/aero25_833_960.jpg","p2":"photos/n2pd_4210_3840.jpg","bl":"photos/bl7c0508_orig.jpg","ri":"photos/riat19_orig.jpg","ds":"photos/dfbnv_sep_orig.jpg","g45":"g960/p45_1.png"}
from PIL import Image, ImageDraw, ImageFilter
A_=[a for a in sys.argv[1:] if "=" not in a]; O=dict(a.split("=") for a in sys.argv[1:] if "=" in a); q=json.load(open("cams.json"))["vues"][A_[0]]; x0,y0,x1,y1=map(float,A_[1:5]); W=int(O.get("larg",900)); s=W/(x1-x0); H=int((y1-y0)*s); g=float(O.get("g",.75))
a=Image.open("../../recherche/empennage/"+SRC[q["photo"]]).convert("RGB").transform((W,H),Image.EXTENT,(x0,y0,x1,y1),Image.BICUBIC); A=np.asarray(a).astype(float); lo,hi=np.percentile(A,[.5,99.5]); a=Image.fromarray((255*np.clip((A-lo)/(hi-lo),0,1)**g).astype(np.uint8))
r=Image.open("vues/r_%s.png"%A_[0]).convert("RGB"); k=r.size[0]/q["w"]; r=r.transform((W,H),Image.EXTENT,((x0-q["x0"])*k,(y0-q["y0"])*k,(x1-q["x0"])*k,(y1-q["y0"])*k),Image.BICUBIC)
G=np.asarray(r.convert("L").filter(ImageFilter.GaussianBlur(1.2))).astype(float); m=np.hypot(*np.gradient(G))>float(O.get("seuil",5)); b=np.asarray(a).copy(); b[m]=(0,255,0); o=Image.new("RGB",(W*3+12,H)); L=[Image.fromarray(b),a,r]
for i,im in enumerate(L): o.paste(im,(i*(W+6),0))
d=ImageDraw.Draw(o); p=10 if x1-x0<400 else 50
for i in range(3):
    k=i*(W+6)
    for u in range(int(x0//p+1)*p,int(x1),p): d.line([(k+(u-x0)*s,0),(k+(u-x0)*s,8)],fill=(255,0,0),width=2); d.text((k+(u-x0)*s+2,2),str(u),fill=(255,0,0))
    for v in range(int(y0//p+1)*p,int(y1),p): d.line([(k,(v-y0)*s),(k+8,(v-y0)*s)],fill=(255,0,255),width=2); d.text((k+10,(v-y0)*s-5),str(v),fill=(255,0,255))
o.save("ref/t3.jpg",quality=92); print(o.size)
