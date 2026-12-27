import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/trappes")
from mes import *
from PIL import Image, ImageDraw
im=Image.open(W+"vues/3l95vt.jpg").convert("RGB"); k=im.width/1172; print(im.size,k)
def coupe(x0,y0,x1,y1,z,nom):
    a=im.crop((int(x0*k),int(y0*k),int(x1*k),int(y1*k))).resize((int((x1-x0)*z),int((y1-y0)*z)),Image.LANCZOS); d=ImageDraw.Draw(a)
    for x in range(int(x0)//10*10+10,int(x1),10): d.line([((x-x0)*z,0),((x-x0)*z,a.height)],fill=(0,255,255) if x%50==0 else (0,90,90)); d.text(((x-x0)*z+2,2),str(x),fill=(255,255,0))
    for y in range(int(y0)//10*10+10,int(y1),10): d.line([(0,(y-y0)*z),(a.width,(y-y0)*z)],fill=(0,255,255) if y%50==0 else (0,90,90)); d.text((2,(y-y0)*z+2),str(y),fill=(255,255,0))
    a.save(W+"travail/trappes/ref/"+nom); print(nom,a.size)
coupe(870,225,965,375,12,"cg.jpg"); coupe(55,235,185,385,12,"cd.jpg")
