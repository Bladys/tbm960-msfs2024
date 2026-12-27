# usage: mosaique.py out.jpg cols cellw  label|src|x0|y0|x1|y1 ...   (crop box in source pixels)
import sys
from PIL import Image, ImageDraw, ImageOps
Image.MAX_IMAGE_PIXELS=None
out, cols, cw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
cells=[]; cache={}
for a in sys.argv[4:]:
    lab, src, x0,y0,x1,y1 = a.split("|")
    if src not in cache: cache[src]=ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    im=cache[src].crop((int(x0),int(y0),int(x1),int(y1)))
    s=cw/im.width
    im=im.resize((cw,max(1,round(im.height*s))),Image.LANCZOS)
    ImageDraw.Draw(im).rectangle((0,0,8+7*len(lab+f' x{s:.2f}'),13),fill=(0,0,0)); ImageDraw.Draw(im).text((3,1),f"{lab} x{s:.2f}",fill=(255,255,0))
    cells.append(im)
rows=[cells[i:i+cols] for i in range(0,len(cells),cols)]
H=sum(max(c.height for c in r)+6 for r in rows); W=cols*(cw+6)
sheet=Image.new("RGB",(W,H),(60,60,60)); y=0
for r in rows:
    x=0
    for c in r: sheet.paste(c,(x,y)); x+=cw+6
    y+=max(c.height for c in r)+6
sheet.save(out,quality=92); print(out,sheet.size)
