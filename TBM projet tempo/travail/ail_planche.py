# planche contact : ail_planche.py sortie colonnes largeur fichiers...
import sys,os
from PIL import Image, ImageDraw, ImageFont, ImageOps
Image.MAX_IMAGE_PIXELS=None
out,nc,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); fs=sys.argv[4:]
h=int(w*0.72); f=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",15)
nl=(len(fs)+nc-1)//nc
S=Image.new("RGB",(nc*w,nl*(h+18)),(255,255,255)); d=ImageDraw.Draw(S)
for i,p in enumerate(fs):
    try:
        im=ImageOps.exif_transpose(Image.open(p)); s=im.size; im=im.convert("RGB"); im.thumbnail((w-4,h-4))
    except Exception as e:
        print("illisible",p,e); continue
    x,y=(i%nc)*w,(i//nc)*(h+18); S.paste(im,(x+2,y+18)); d.text((x+3,y+1),f"{i}: {os.path.basename(p)} {s[0]}x{s[1]}",fill=(200,0,0),font=f)
S.save(out,quality=88); print(out,S.size,len(fs))
