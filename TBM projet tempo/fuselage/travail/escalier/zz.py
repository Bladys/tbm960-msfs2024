# planche photo / contour / rendu agrandie : zz.py vue x0,y0,x1,y1 (px de la vue) facteur sortie [dossier]
import sys
from PIL import Image, ImageFilter, ImageChops
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"
v,b,f,s=sys.argv[1],[int(q) for q in sys.argv[2].split(",")],float(sys.argv[3]),sys.argv[4]; d=sys.argv[5] if len(sys.argv)>5 else "vues"
p=Image.open(W+"vues_fus/%s.jpg"%v).convert("RGB"); r=Image.open(W+"travail/escalier/%s/r_%s.png"%(d,v)).convert("RGB").resize(p.size)
p,r=p.crop(b),r.crop(b); t=(int(p.width*f),int(p.height*f)); p,r=p.resize(t,Image.LANCZOS),r.resize(t,Image.LANCZOS)
g=r.convert("L").filter(ImageFilter.GaussianBlur(1)).filter(ImageFilter.FIND_EDGES).point(lambda x:255 if x>14 else 0); c=p.copy(); c.paste((0,255,60),mask=g)
im=Image.new("RGB",(t[0]*3+16,t[1]),"white"); [im.paste(q,(i*(t[0]+8),0)) for i,q in enumerate((p,c,r))]; im.save(s,quality=90); print(s,im.size)
