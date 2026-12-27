# usage: planche.py out.jpg cols cellw label=path label=path ...
import sys
from PIL import Image, ImageOps, ImageDraw
Image.MAX_IMAGE_PIXELS=None
out, cols, cw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
cells=[]
for a in sys.argv[4:]:
    lab,p = a.split("=",1)
    im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
    s = cw/im.width
    im2 = im.resize((cw, max(1,round(im.height*s))), Image.LANCZOS)
    d = ImageDraw.Draw(im2); t=f"{lab} {im.width}x{im.height}"
    d.rectangle((0,0,8*len(t)+8,16), fill=(0,0,0)); d.text((4,2), t, fill=(255,255,0))
    cells.append(im2)
rows=[cells[i:i+cols] for i in range(0,len(cells),cols)]
H=sum(max(c.height for c in r)+4 for r in rows)
sheet=Image.new("RGB",(cols*(cw+4),H),(60,60,60)); y=0
for r in rows:
    x=0
    for c in r: sheet.paste(c,(x,y)); x+=cw+4
    y+=max(c.height for c in r)+4
sheet.save(out,quality=88); print(out, sheet.size)
