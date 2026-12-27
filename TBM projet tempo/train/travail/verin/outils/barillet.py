# profondeur reelle du barillet de l'anneau : cercles de rayon R a plusieurs abscisses X (repere de l'anneau), poses sur les photos
import sys; sys.dont_write_bytecode=True
from repere_anneau import *
from PIL import Image, ImageDraw, ImageFont, ImageOps
FT=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",15); OO=dict(q1=(0,0),q2=(950,0),q3=(0,712),q4=(950,712)); A=sys.argv[1:]; R=float(A[0]) if A else 1.45; XS=[float(q) for q in A[1].split(",")] if len(A)>1 else [-.4,.4,.8,1.2]
COL=[(255,60,60),(60,255,60),(90,150,255),(255,220,0),(255,0,255),(0,255,255)]; t=np.linspace(0,2*np.pi,181); L_=[]
print("bague : epaisseur",round(float(x[5]),2),"rayons",np.round(x[6:8],2),"face interieure en X",round(float(loc(ci)[0]),2),"exterieure",round(float(loc(ce)[0]),2))
for v,b in (("lh3",(555,120,715,270)),("lh1",(640,375,765,500)),("lh4",(560,300,720,460)),("rh3",(530,150,660,280)),("rh1",(610,430,760,570)),("rh4",(760,350,900,480)),("rh2",(580,260,700,370)),("lh2",(700,330,830,460))):
    k=4.4; x0,y0,x1,y1=b; im=Image.open(W+"/bas/mount_%s.jpg"%v[:2]).convert("RGB"); ox,oy=OO["q"+v[2]]; c=ImageOps.autocontrast(im.crop((ox+x0,oy+y0,ox+x1,oy+y1)),cutoff=1).resize((int((x1-x0)*k),int((y1-y0)*k)),Image.LANCZOS); d=ImageDraw.Draw(c)
    if v not in J["poses"]: continue
    nu=c.copy()
    for X_,col in zip(XS,COL):
        P=pj(v,glob(np.stack([np.full(181,X_),R*np.cos(t),R*np.sin(t)],1))); Q=[((p[0]-x0)*k,(p[1]-y0)*k) for p in P]; d.line(Q,fill=col,width=1)
    d.text((4,4),v,fill=(255,120,255),font=FT); L_.append(nu); L_.append(c)
for i,(X_,col) in enumerate(zip(XS,COL)): ImageDraw.Draw(L_[1]).text((4,24+18*i),"X %.2f"%X_,fill=col,font=FT)
xx=yy=h=0; pos=[]; larg=2720
for i in range(0,len(L_),2):
    w=L_[i].width+L_[i+1].width+6
    if xx+w>larg: xx=0; yy+=h+8; h=0
    pos+=[(xx,yy),(xx+L_[i].width+4,yy)]; xx+=w+10; h=max(h,L_[i].height)
P=Image.new("RGB",(larg,yy+h))
for i,p in zip(L_,pos): P.paste(i,p)
P.save(W+"/train/travail/verin/ref/barillet.jpg",quality=92); print(P.size)
