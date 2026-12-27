# zoom.py src dst x0 y0 x1 y1 (pixels d'origine) facteur [contraste] [pas de grille]
import sys
from PIL import Image, ImageEnhance, ImageDraw
Image.MAX_IMAGE_PIXELS=None
s,d=sys.argv[1:3]; x0,y0,x1,y1=[int(float(v)) for v in sys.argv[3:7]]; f=float(sys.argv[7]); c=float(sys.argv[8]) if len(sys.argv)>8 else 1.15; g=int(sys.argv[9]) if len(sys.argv)>9 else 0
im=Image.open(s).convert("RGB").crop((x0,y0,x1,y1)); im=im.resize((int(im.width*f),int(im.height*f)),Image.LANCZOS); im=ImageEnhance.Contrast(im).enhance(c)
if g:
    dr=ImageDraw.Draw(im)
    for x in range((x0//g+1)*g,x1,g): dr.line([((x-x0)*f,0),((x-x0)*f,im.height)],fill=(255,120,0)); dr.text(((x-x0)*f+2,2),str(x),fill=(255,0,0))
    for y in range((y0//g+1)*g,y1,g): dr.line([(0,(y-y0)*f),(im.width,(y-y0)*f)],fill=(60,120,255)); dr.text((2,(y-y0)*f+2),str(y),fill=(255,0,255))
im.save(d); print(d.split("/")[-1],im.size)
