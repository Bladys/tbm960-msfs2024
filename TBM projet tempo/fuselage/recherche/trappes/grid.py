# grid.py in out x0 y0 x1 y1 scale step   : crop with a labelled pixel grid (coordinates of the original)
import sys
from PIL import Image, ImageDraw, ImageEnhance
im=Image.open(sys.argv[1]).convert("RGB")
x0,y0,x1,y1=[int(float(v)) for v in sys.argv[3:7]]
s=float(sys.argv[7]); st=int(sys.argv[8])
g=float(sys.argv[9]) if len(sys.argv)>9 else 1.0
c=im.crop((x0,y0,x1,y1)).resize((int((x1-x0)*s),int((y1-y0)*s)),Image.LANCZOS)
if g!=1.0:
    c=c.point(lambda v:int(255*(v/255.0)**g))
d=ImageDraw.Draw(c)
for x in range((x0//st)*st,x1+1,st):
    if x>=x0:
        X=(x-x0)*s; d.line([(X,0),(X,c.height)],fill=(0,255,255),width=1); d.text((X+2,2),str(x),fill=(255,255,0))
for y in range((y0//st)*st,y1+1,st):
    if y>=y0:
        Y=(y-y0)*s; d.line([(0,Y),(c.width,Y)],fill=(0,255,255),width=1); d.text((2,Y+2),str(y),fill=(255,255,0))
c.save(sys.argv[2],quality=93); print(im.size,'->',c.size)
