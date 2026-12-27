import sys
from PIL import Image, ImageDraw
O="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/antennes/img/"
f,x0,y0,x1,y1,z,out=sys.argv[1],*map(int,sys.argv[2:7]),sys.argv[7]
pas=int(sys.argv[8]) if len(sys.argv)>8 else 10
im=Image.open(O+f).convert("RGB")
c=im.crop((x0,y0,x1,y1)).resize(((x1-x0)*z,(y1-y0)*z),Image.LANCZOS)
d=ImageDraw.Draw(c)
for x in range((x0//pas+1)*pas,x1,pas):
    X=(x-x0)*z; big=(x%(5*pas)==0); d.line([(X,0),(X,26 if big else 12)],fill=(255,0,0))
    if big: d.text((X+2,12),str(x),fill=(255,0,0))
for y in range((y0//pas+1)*pas,y1,pas):
    Y=(y-y0)*z; big=(y%(5*pas)==0); d.line([(0,Y),(26 if big else 12,Y)],fill=(255,0,0))
    if big: d.text((12,Y+2),str(y),fill=(255,0,0))
c.save(O+out,quality=93); print(im.size,c.size)
