# dessine les coupes ecrites par coupe_maille.py : arguments npy, sortie, echelle (px/po), puis a:cx,cy ...
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
R=np.load(sys.argv[1]); z=float(sys.argv[3]); C=[(float(q.split(":")[0]),[float(v) for v in q.split(":")[1].split(",")]) for q in sys.argv[4:]]; f=ImageFont.truetype("arial.ttf",15); L=min(4,len(C)); H=(len(C)+L-1)//L; im=Image.new("RGB",(L*600,H*560),(255,255,255)); d=ImageDraw.Draw(im)
for k,(a,(cx,cy)) in enumerate(C):
    ox,oy=(k%L)*600,(k//L)*560; T=Image.new("RGB",(600,560),(255,255,255)); e=ImageDraw.Draw(T); px=lambda P:(300+(P[0]-cx)*z,280-(P[1]-cy)*z)
    for s in R[np.abs(R[:,1]-a)<1e-6]:
        c=[(200,20,20),(240,140,0),(160,0,160)][int(min(s[2],2))] if s[0]==0 else (20,130,20); A,B=px(s[3:5]),px(s[6:8]); e.line([A,B],fill=c,width=2)
        for q in (A,B): e.ellipse([q[0]-3,q[1]-3,q[0]+3,q[1]+3],fill=c)
        for q,n in ((A,s[9:12]),(B,s[12:15])): e.line([q,(q[0]+30*n[0],q[1]-30*n[1])],fill=(130,130,255))
    e.rectangle([0,0,599,559],outline=(0,0,0)); e.text((8,6),"a %.2f (1 po = %d px)"%(a,z),fill=(0,0,0),font=f); im.paste(T,(ox,oy))
im.save(sys.argv[2],quality=92)
