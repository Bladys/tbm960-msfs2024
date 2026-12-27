import sys,json,math; sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/verin/outils")
from cale_hl import proj; import numpy as np
from PIL import Image, ImageDraw
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; J=json.load(open(W+"/train/travail/verin/cale_hl.json")); c=np.array(J["cam"]); D=2.95
z=5.0; b=(410,190,700,420); im=Image.open(W+"/ngcomp/crops/hl_full.png").convert("RGB").crop(b).resize((int(290*z),int(230*z)),Image.LANCZOS); d=ImageDraw.Draw(im)
def tr(P,col,w=2): q=(proj(c,np.array(P,float)/D)-np.array(b[:2]))*z; d.line([tuple(v) for v in q],fill=col,width=w)
yl=1.085; r=1.534
th=np.radians(np.linspace(-180,180,181))
# profil : cercle r et tangente au fut (x=1.475 a z=zt)
for y,col in ((yl,(0,255,0)),(-yl,(0,160,255))):
    tr([(r*math.cos(t),y,r*math.sin(t)) for t in np.radians(np.linspace(0,-180,91))],col)
    tr([(1.534,y,0),(1.475,y,1.09),(1.475,y,2.0)],col); tr([(-1.534,y,0),(-1.475,y,1.09)],col)
    tr([(math.sqrt(1.475**2-yl**2),y,z_) for z_ in (1.09,2.5)],(255,0,255))
tr([(1.475*math.cos(t),1.475*math.sin(t),1.09) for t in th],(255,0,0))
# intersection du prisme avec un cone ou une sphere : coins coupes par le cylindre du fut prolonge r=1.534
tr([(math.sqrt(max(1.95**2-yl*yl,0)),yl,.1),(math.sqrt(1.44**2-yl*yl),yl,1.62)],(255,255,0))
im.save("vues/langue.jpg",quality=92); print(im.size)
