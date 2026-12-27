# mosaique de recadrages agrandis avec grille : ail_mosaique.py <src> <sortie> <cote px> <zoom> <ncols> x,y x,y ...
import sys
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS=None
src,out,c,k,nc=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
im=Image.open(src).convert("RGB"); f=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",13)
P=[tuple(float(v) for v in a.split(",")) for a in sys.argv[6:]]
n=len(P); nl=(n+nc-1)//nc; w=c*k
M=Image.new("RGB",(nc*(w+6),nl*(w+6)),"white")
for i,(cx,cy) in enumerate(P):
    x0,y0=int(cx-c/2),int(cy-c/2)
    t=im.crop((x0,y0,x0+c,y0+c)).resize((w,w),Image.BICUBIC); d=ImageDraw.Draw(t)
    pas=5 if c<=40 else 10
    for x in range((x0//pas+1)*pas,x0+c,pas):
        X=(x-x0)*k; d.line([(X,0),(X,w)],fill=(255,0,0) if x%(2*pas)==0 else (255,170,170)); 
        if x%(2*pas)==0: d.text((X+2,2),str(x),fill=(255,0,0),font=f)
    for y in range((y0//pas+1)*pas,y0+c,pas):
        Y=(y-y0)*k; d.line([(0,Y),(w,Y)],fill=(0,90,255) if y%(2*pas)==0 else (170,190,255))
        if y%(2*pas)==0: d.text((2,Y+1),str(y),fill=(0,60,255),font=f)
    M.paste(t,((i%nc)*(w+6),(i//nc)*(w+6)))
M.save(out,quality=92); print(out,M.size)
