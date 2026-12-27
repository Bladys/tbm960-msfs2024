"""photos.py sortie vue1[:x0,y0,x1,y1] vue2 ... : photo + contours a gauche, rendu a droite (fractions de la vue)."""
import sys
from PIL import Image, ImageFilter
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/"; L=[]; h=int(sys.argv[2])
for a in sys.argv[3:]:
    n,_,c=a.partition(":"); p=Image.open(T+"vues/%s.jpg"%n).convert("RGB"); r=Image.open(T+"travail/corps/vues/r_%s.png"%n).convert("RGB"); r=r.resize(p.size,Image.LANCZOS); b=[float(v) for v in c.split(",")] if c else [0,0,1,1]; b=[int(b[0]*p.width),int(b[1]*p.height),int(b[2]*p.width),int(b[3]*p.height)]
    p,r=p.crop(b),r.crop(b); w=int(h*p.width/p.height); p,r=p.resize((w,h),Image.LANCZOS),r.resize((w,h),Image.LANCZOS); g=r.convert("L").filter(ImageFilter.FIND_EDGES).point(lambda x:255 if x>22 else 0); t=p.copy(); t.paste((0,255,60),mask=g); im=Image.new("RGB",(2*w+6,h)); im.paste(t,(0,0)); im.paste(r,(w+6,0)); L.append(im)
W=max(q.width for q in L); im=Image.new("RGB",(W,sum(q.height+8 for q in L))); y=0
for q in L: im.paste(q,(0,y)); y+=q.height+8
im.save(sys.argv[1],quality=90); print(im.size)
