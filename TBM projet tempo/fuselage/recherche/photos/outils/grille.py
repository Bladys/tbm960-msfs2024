# grille.py out maxw "label|src|x0|y0|x1|y1|pas" ... : stacked crops with a grid labelled in SOURCE pixels
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
Image.MAX_IMAGE_PIXELS=None
out,mw=sys.argv[1],int(sys.argv[2]); tiles=[]
try: ft=ImageFont.truetype("arial.ttf",15)
except Exception: ft=ImageFont.load_default()
for s in sys.argv[3:]:
    lab,src,x0,y0,x1,y1,pas=s.split("|"); x0,y0,x1,y1,pas=map(int,(x0,y0,x1,y1,pas))
    im=ImageOps.exif_transpose(Image.open(src)).convert("RGB").crop((x0,y0,x1,y1))
    k=mw/im.width; im=im.resize((mw,round(im.height*k)),Image.LANCZOS); d=ImageDraw.Draw(im,"RGBA")
    x=(x0//pas+1)*pas
    while x<x1:
        X=(x-x0)*k; d.line((X,0,X,im.height),fill=(255,0,0,90)); d.text((X+2,0),str(x),fill=(255,255,0,255),font=ft,stroke_width=2,stroke_fill=(0,0,0,255)); x+=pas
    y=(y0//pas+1)*pas
    while y<y1:
        Y=(y-y0)*k; d.line((0,Y,im.width,Y),fill=(255,0,0,90)); d.text((2,Y+1),str(y),fill=(255,255,0,255),font=ft,stroke_width=2,stroke_fill=(0,0,0,255)); y+=pas
    d.text((mw//2,2),"%s x%.2f"%(lab,k),fill=(0,255,255,255),font=ft,stroke_width=2,stroke_fill=(0,0,0,255)); tiles.append(im)
H=sum(t.height+4 for t in tiles); o=Image.new("RGB",(mw,H),(40,40,40)); y=0
for t in tiles: o.paste(t,(0,y)); y+=t.height+4
o.save(out,quality=92); print(out,o.size)
