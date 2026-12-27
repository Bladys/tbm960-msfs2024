# comme regle.py, avec eclaircissement gamma
import sys
from PIL import Image, ImageDraw
O="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/antennes/img/"
f,x0,y0,x1,y1,z,g,out=sys.argv[1],*map(int,sys.argv[2:7]),float(sys.argv[7]),sys.argv[8]
im=Image.open(O+f).convert("RGB")
c=im.crop((x0,y0,x1,y1)).resize(((x1-x0)*z,(y1-y0)*z),Image.LANCZOS)
c=c.point([int(255*((i/255)**(1/g))) for i in range(256)]*3)
d=ImageDraw.Draw(c)
for x in range((x0//10+1)*10,x1,10):
    X=(x-x0)*z; big=(x%50==0); d.line([(X,0),(X,26 if big else 12)],fill=(255,0,0))
    if big: d.text((X+2,12),str(x),fill=(255,0,0))
for y in range((y0//10+1)*10,y1,10):
    Y=(y-y0)*z; big=(y%50==0); d.line([(0,Y),(26 if big else 12,Y)],fill=(255,0,0))
    if big: d.text((12,Y+2),str(y),fill=(255,0,0))
c.save(O+out,quality=93); print(im.size,c.size)
