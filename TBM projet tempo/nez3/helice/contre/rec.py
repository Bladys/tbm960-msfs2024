# -*- coding: utf-8 -*-
"""recadre : python rec.py sortie source x0 y0 x1 y1 echelle [gamma] [grille]"""
import sys
from PIL import Image, ImageDraw
import numpy as np
Image.MAX_IMAGE_PIXELS=None
P="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/pointage/photos/"
def rec(src,b,e,g=1.0,pas=0,auto=False):
    src=src if "/" in src or "\\" in src else P+src+".jpg"
    im=Image.open(src).convert("RGB").crop(b); im=im.resize((round(im.width*e),round(im.height*e)),Image.LANCZOS)
    a=np.asarray(im).astype(float)/255
    if auto:
        lo,hi=np.percentile(a,.5),np.percentile(a,99.5); a=np.clip((a-lo)/(hi-lo),0,1)
    im=Image.fromarray((255*a**(1/g)).clip(0,255).astype(np.uint8))
    if pas:
        d=ImageDraw.Draw(im)
        for x in range(-(-b[0]//pas)*pas,b[2],pas): X=(x-b[0])*e; d.line([(X,0),(X,im.height)],fill=(255,255,0)); d.text((X+2,1),str(x),fill=(255,0,0))
        for y in range(-(-b[1]//pas)*pas,b[3],pas): Y=(y-b[1])*e; d.line([(0,Y),(im.width,Y)],fill=(255,255,0)); d.text((1,Y+1),str(y),fill=(255,0,0))
    return im
if __name__=="__main__":
    a=sys.argv; b=tuple(int(v) for v in a[3:7]); e=float(a[7]); g=float(a[8]) if len(a)>8 else 1.0; pas=int(a[9]) if len(a)>9 else 0
    im=rec(a[2],b,e,g,pas,auto=len(a)>10); im.save(a[1]); print(im.size)
