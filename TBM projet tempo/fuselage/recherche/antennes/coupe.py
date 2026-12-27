# coupe.py image x0 y0 x1 y1 zoom sortie   (coordonnees dans l'image d'origine ; si x1<=1 : fractions)
import sys, os
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
O="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/antennes/img/"
src=sys.argv[1]; x0,y0,x1,y1=[float(v) for v in sys.argv[2:6]]; z=float(sys.argv[6]); out=sys.argv[7]
im=Image.open(O+src if not os.path.isabs(src) else src).convert("RGB"); W,H=im.size
if x1<=1.0001 and y1<=1.0001: x0,x1,y0,y1=x0*W,x1*W,y0*H,y1*H
c=im.crop((int(x0),int(y0),int(x1),int(y1)))
c=c.resize((int(c.width*z),int(c.height*z)),Image.LANCZOS); c.save(O+out,quality=92); print(W,H,"->",c.size)
