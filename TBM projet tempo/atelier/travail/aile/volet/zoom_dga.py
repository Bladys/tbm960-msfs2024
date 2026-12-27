# -*- coding: utf-8 -*-
"""agrandissement de la photo DGA autour d'un rail, avec la grille (s, t) de la peau du volet sorti et du rail. zoom_dga.py I|E sortie [k]"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet")
from pose_dga import *
import numpy as np
from PIL import Image,ImageDraw,ImageFont
cote=sys.argv[1]; sortie=sys.argv[2]; box=(1650,1180,1760,1290) if cote=="I" else (690,1530,800,1640); k=int(sys.argv[3]) if len(sys.argv)>3 else 16
R=G.RAIL_I if cote=="I" else G.RAIL_E; r=471. if cote=="I" else 290.
im=Image.open(SRC).convert("RGB").crop(box); im=im.resize((im.width*k,im.height*k),Image.LANCZOS); a=np.asarray(im,float); hi=np.percentile(a,96); im=Image.fromarray((np.clip(a/hi,0,1)**.6*255).astype(np.uint8)); d=ImageDraw.Draw(im); f=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",20)
def dess(P,deg,col,w=1): d.line([((u-box[0])*k,(v-box[1])*k) for u,v in px(P,deg)],fill=col,width=w)
ts=(9.,16.,33.,60.,100.) if cote=="I" else (-9.,-16.,-33.,-60.,-100.)
G_={}
for t in ts:
    P,q=section_plan(R,t); m=int(q[:,0].argmin()); i=np.arange(20,m+1); P,q=P[i],q[i]; G_[t]=(P,q); dess(P,34.,{9.:(0,255,255),16.:(255,255,0),33.:(255,0,0)}.get(abs(t),(255,0,255)))
    p=px(P); j=int(np.argmin(p[:,1])); u,v=(p[j]-box[:2])*k; d.ellipse([u-5,v-5,u+5,v+5],outline=(0,160,0),width=2); print("t",t,"horizon s %.0f"%q[j,0],"px",p[j])
for s in (-120,-100,-80,-60,-40,-20,0,20,40,60):
    L=[]
    for t in ts:
        P,q=G_[t]; j=np.argsort(q[:,0]); L.append([np.interp(s,q[j,0],P[j,c]) for c in range(3)])
    dess(np.array(L),34.,(255,0,0)); u,v=(px(np.array(L[2]))[0]-box[:2])*k; d.text((u+4,v-10),str(s),fill=(160,0,0),font=f)
an=np.radians(np.linspace(0,60,60))
for t in (-7.,7.): dess(R.pt(r*np.sin(an),r*np.cos(an),t),0.,(0,200,0))
im.save(O+"ref/"+sortie,quality=93); print(im.size)
