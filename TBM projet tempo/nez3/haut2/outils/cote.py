# cote.py <dossier de vues> <vue> <sortie> [zone x0,y0,x1,y1 en 1172x938] [gain photo] [gamma photo] [gain rendu] : photo | rendu, meme cadrage
import sys, json, numpy as np
from PIL import Image
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; H=W+"/nez3/haut2"
d,v,out=sys.argv[1:4]; z=[float(x) for x in sys.argv[4].split(",")] if len(sys.argv)>4 and sys.argv[4]!="-" else [0,0,1172,938]
kp=float(sys.argv[5]) if len(sys.argv)>5 else 1.3; gp=float(sys.argv[6]) if len(sys.argv)>6 else .6; kr=float(sys.argv[7]) if len(sys.argv)>7 else 1.2
q=json.load(open(H+"/vues.json"))[v]; f=W+"/train/"+q["fichier"]; import os
if not os.path.exists(f): f=W+"/"+q["fichier"]
p=Image.open(f).convert("RGB"); 
if q["photo"] in ("z1","j7","j9"): p=p.crop((q["x0"],q["y0"],q["x0"]+q["w"],q["y0"]+int(q["w"]*.8)))
p=p.resize((1172,938),Image.LANCZOS)
L=[]
for i,r in enumerate(d.split("+")):
    L.append(Image.open(H+"/vues/%s/r_%s.png"%(r,v)).convert("RGB").resize((1172,938),Image.LANCZOS))
def g(im,k,gm): a=np.asarray(im)/255.; return Image.fromarray((255*np.clip(a*k,0,1)**gm).astype("uint8"))
h=1100; w=int(h*(z[2]-z[0])/(z[3]-z[1])); T=[g(p,kp,gp)]+[g(r,kr,.8) for r in L]; T=[t.crop([int(c) for c in z]).resize((w,h),Image.LANCZOS) for t in T]
o=Image.new("RGB",(w*len(T)+8*(len(T)-1),h),(255,0,255))
for i,t in enumerate(T): o.paste(t,(i*(w+8),0))
if o.size[0]>2400: o=o.resize((2400,int(o.size[1]*2400/o.size[0])),Image.LANCZOS)
o.save(H+"/img/"+out); print(o.size)
