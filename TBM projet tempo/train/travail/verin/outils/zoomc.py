# zooms contrastes dans les blancs, avec regle et axes du repere de l'anneau
import sys; sys.dont_write_bytecode=True
from repere_anneau import *
from PIL import Image, ImageDraw, ImageFont
import numpy as np
FT=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",13); OO=dict(q1=(0,0),q2=(950,0),q3=(0,712),q4=(950,712))
def z(v,x0,y0,x1,y1,k,pts=(),axes=None,bas=90):
    im=Image.open(W+"/bas/mount_%s.jpg"%v[:2]).convert("RGB"); ox,oy=OO["q"+v[2]]; c=im.crop((ox+x0,oy+y0,ox+x1,oy+y1)).resize((int((x1-x0)*k),int((y1-y0)*k)),Image.LANCZOS); a=np.asarray(c).astype(float); a=np.clip((a-bas)/(255-bas),0,1)**2.2*255; c=Image.fromarray(a.astype(np.uint8)); d=ImageDraw.Draw(c)
    for t in range((x0//10+1)*10,x1,10): d.line([((t-x0)*k,0),((t-x0)*k,6)],fill=(0,255,255)); d.text(((t-x0)*k+2,5),str(t),fill=(255,255,0),font=FT)
    for t in range((y0//10+1)*10,y1,10): d.line([(0,(t-y0)*k),(6,(t-y0)*k)],fill=(0,255,255)); d.text((8,(t-y0)*k-7),str(t),fill=(255,255,0),font=FT)
    if axes is not None:
        o=np.array(axes,float); P=pj(v,[glob(o),glob(o+[1,0,0]),glob(o+[0,1,0]),glob(o+[0,0,1])]); Q=[((p[0]-x0)*k,(p[1]-y0)*k) for p in P]
        for q,col,n in zip(Q[1:],((255,60,60),(60,255,60),(90,120,255)),"XYZ"): d.line([Q[0],q],fill=col,width=2); d.text(q,n,fill=col,font=FT)
    for n,p in pts: u=pj(v,glob(p))[0]; q=((u[0]-x0)*k,(u[1]-y0)*k); d.ellipse((q[0]-4,q[1]-4,q[0]+4,q[1]+4),outline=(255,0,0),width=2); d.text((q[0]+5,q[1]-6),n,fill=(255,60,60),font=FT)
    d.text((c.width-40,4),v,fill=(255,120,255),font=FT); return c
def pl(nom,L,larg=1800):
    x=y=h=0; pos=[]
    for i in L:
        if x+i.width>larg and x: x=0; y+=h+6; h=0
        pos.append((x,y)); x+=i.width+6; h=max(h,i.height)
    P=Image.new("RGB",(larg,y+h))
    for i,p in zip(L,pos): P.paste(i,p)
    P.save(W+"/train/travail/verin/ref/"+nom+".jpg",quality=93); print(nom,P.size)
if __name__=="__main__":
    a=(-1.7,.3,2.4)
    pl("q_tole1",[z("lh3",650,140,750,225,9,axes=a),z("lh2",780,375,845,490,8,axes=a),z("lh4",645,310,725,400,9,axes=a),z("lh1",715,375,765,430,12,axes=a,bas=150)])
    pl("q_tole2",[z("rh4",840,355,949,450,9,axes=a),z("rh1",695,440,790,525,9,axes=a,bas=150),z("rh2",655,300,715,370,11,axes=a,bas=150),z("rh3",605,165,665,220,11,axes=a,bas=150)])
