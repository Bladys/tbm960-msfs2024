# loupe(sortie, largeur, gamma, "fichier@x,y,w,h" ...) : decoupes agrandies, contraste etale, regles en pixels de l'original
import sys, numpy as np
from PIL import Image, ImageDraw
out=sys.argv[1]; Wd=int(sys.argv[2]); G=float(sys.argv[3]); L=[]
for spec in sys.argv[4:]:
    p,_,c=spec.rpartition('@'); c=c.split('/'); g=float(c[1]) if len(c)>1 else G; x,y,w,h=[int(float(v)) for v in c[0].split(',')]
    a=np.asarray(Image.open(p).convert('RGB').crop((x,y,x+w,y+h))).astype(float); lo,hi=np.percentile(a,.5),np.percentile(a,99.5); a=np.clip((a-lo)/max(hi-lo,1),0,1)**g*255
    s=Wd/w; im=Image.fromarray(a.astype(np.uint8)).resize((Wd,int(h*s)),Image.LANCZOS); d=ImageDraw.Draw(im); pas=10
    for q in (10,20,50,100,200,500):
        if q*s>=28: pas=q; break
    for k in range((x//pas+1)*pas,x+w,pas):
        X=int((k-x)*s); gd=(k//pas)%5==0; d.line((X,0,X,18 if gd else 8),fill=(255,60,60))
        if gd or pas*s>70: d.text((X+2,8),str(k),fill=(255,255,0))
    for k in range((y//pas+1)*pas,y+h,pas):
        Y=int((k-y)*s); gd=(k//pas)%5==0; d.line((0,Y,18 if gd else 8,Y),fill=(255,60,60))
        if gd or pas*s>70: d.text((3,Y+1),str(k),fill=(255,255,0))
    d.text((60,24),p.replace('\\','/').rsplit('/',1)[1],fill=(0,255,0)); L.append(im)
o=Image.new('RGB',(Wd,sum(i.height+6 for i in L)-6),(255,0,255)); Y=0
for i in L: o.paste(i,(0,Y)); Y+=i.height+6
o.save(out,quality=92); print(out,o.size)
