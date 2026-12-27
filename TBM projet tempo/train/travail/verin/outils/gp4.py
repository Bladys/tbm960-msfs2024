# recadre les deux gros plans sur la tole : photo | contours | rendu
from PIL import Image
B="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/verin/vues/"
R=[]
for v,b in (("rh",(1050,620,1800,1300)),("lh",(1000,700,1780,1240))):
    im=Image.open(B+"gp2_%s.jpg"%v); w=(im.width-12)//3; a=im.crop((0,0,w,im.height)).crop(b); c=im.crop((2*w+12,0,im.width,im.height)).crop(b); m=im.crop((w+6,0,2*w+6,im.height)).crop(b); o=Image.new("RGB",(a.width*3+12,a.height)); [o.paste(q,(i*(a.width+6),0)) for i,q in enumerate((a,m,c))]; R.append(o)
P=Image.new("RGB",(max(i.width for i in R),sum(i.height+6 for i in R))); y=0
for i in R: P.paste(i,(0,y)); y+=i.height+6
P.save(B+"gp4.jpg",quality=92); print(P.size)
