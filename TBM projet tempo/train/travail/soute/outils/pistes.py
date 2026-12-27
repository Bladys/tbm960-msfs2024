# points suivis de la video (image t=410.0) reportes sur la photo z1ljcq, agrandie
import sys
from PIL import Image, ImageDraw, ImageFont
SP="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"
L=open(SP+"/ngfit/well/tracks.txt").read().split("\n"); T=[float(x) for x in L[0].split()[1].split(",")]; k=T.index(410.0); P={}
for l in L[1:]:
    w=l.split()
    if len(w)>k+1 and w[k+1]!="-": P[w[0]]=tuple(float(v) for v in w[k+1].split(","))
im=Image.open(SP+"/train/photos/z1ljcq.jpg").convert("RGB"); print(im.size)
def planche(x0,y0,x1,y1,e,out,noms=True):
    c=im.crop((x0,y0,x1,y1)).resize((int((x1-x0)*e),int((y1-y0)*e)),Image.LANCZOS); d=ImageDraw.Draw(c); f=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",13)
    for n,(u,v) in P.items():
        X,Y=(u/1.5-x0)*e,(v/1.5-y0)*e
        if 0<X<c.width and 0<Y<c.height: d.ellipse((X-3,Y-3,X+3,Y+3),outline=(255,0,255),width=1); d.text((X+5,Y-7),n,fill=(0,255,255),font=f)
    c.save(out,quality=92)
planche(340,60,820,420,3.2,SP+"/train/travail/soute/cmp/pistes_haut.jpg")
planche(340,300,820,660,3.2,SP+"/train/travail/soute/cmp/pistes_bas.jpg")
