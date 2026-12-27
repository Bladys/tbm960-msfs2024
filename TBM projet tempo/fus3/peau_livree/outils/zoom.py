# recadrage agrandi d'une photo avec graduations en pixels de la photo : zoom.py <photo> x0 y0 x1 y1 <sortie> [largeur] [gamma]
import sys
from PIL import Image, ImageDraw
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
ph,x0,y0,x1,y1,so=sys.argv[1],*map(int,sys.argv[2:6]),sys.argv[6]; L=int(sys.argv[7]) if len(sys.argv)>7 else 1600; gm=float(sys.argv[8]) if len(sys.argv)>8 else 1.0
f=ph if "/" in ph else W+"fuselage/pointage/photos/%s.jpg"%ph; im=Image.open(f).convert("RGB").crop((x0,y0,x1,y1)); k=L/(x1-x0); im=im.resize((L,int((y1-y0)*k)),Image.LANCZOS)
if gm!=1: im=im.point([int(255*(i/255)**(1/gm)) for i in range(256)]*3)
d=ImageDraw.Draw(im); pas=[p for p in (1,2,5,10,20,50,100,200,500) if p*k>=70][0]
for x in range((x0//pas+1)*pas,x1,pas): X=(x-x0)*k; d.line((X,0,X,8),fill=(255,255,0)); d.text((X+2,1),str(x),fill=(255,255,0))
for y in range((y0//pas+1)*pas,y1,pas): Y=(y-y0)*k; d.line((0,Y,8,Y),fill=(255,255,0)); d.text((2,Y+1),str(y),fill=(255,255,0))
im.save(so,quality=92); print(so,im.size,"%.2f px/px"%k)
