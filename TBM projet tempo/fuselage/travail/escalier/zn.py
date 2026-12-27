# planche photo N2PD / contour / rendu : zn.py vue x0,y0,x1,y1 facteur sortie [2 = photo+contour seulement]
import sys
from PIL import Image, ImageFilter
v,b,f,s=sys.argv[1],[int(q) for q in sys.argv[2].split(",")],float(sys.argv[3]),sys.argv[4]
p=Image.open("ref/%s.jpg"%v).convert("RGB"); r=Image.open("vues/r_%s.png"%v).convert("RGB").resize(p.size); p,r=p.crop(b),r.crop(b); t=(int(p.width*f),int(p.height*f)); p,r=p.resize(t,Image.LANCZOS),r.resize(t,Image.LANCZOS)
g=r.convert("L").filter(ImageFilter.GaussianBlur(1)).filter(ImageFilter.FIND_EDGES).point(lambda x:255 if x>12 else 0); c=p.copy(); c.paste((0,255,60),mask=g)
L=(p,c,r) if len(sys.argv)<6 else (c,r); im=Image.new("RGB",(t[0]*len(L)+8*(len(L)-1),t[1]),"white"); [im.paste(q,(i*(t[0]+8),0)) for i,q in enumerate(L)]; im.save(s,quality=90); print(s,im.size)
