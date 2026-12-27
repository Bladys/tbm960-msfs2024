# Decoupe et agrandit une vignette de planche, avec une grille de coordonnees en pixels de la vignette.
# loupe.py <planche> <col> <lig> x0,y0,x1,y1 sortie [facteur] [pas]
import sys
from PIL import Image, ImageDraw, ImageFont
R=r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"
nom,c,l,b,s=sys.argv[1:6]; k=float(sys.argv[6]) if len(sys.argv)>6 else 2.0; pas=int(sys.argv[7]) if len(sys.argv)>7 else 50
im=Image.open(f"{R}/bas/{nom}.jpg").convert("RGB"); W,H=950,712; t=im.crop((int(c)*W,int(l)*H,int(c)*W+W,int(l)*H+H))
if nom=="shimmy": pass
x0,y0,x1,y1=[int(v) for v in b.split(",")]; q=t.crop((x0,y0,x1,y1)).resize((int((x1-x0)*k),int((y1-y0)*k)),Image.LANCZOS); d=ImageDraw.Draw(q); f=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",13)
for x in range((x0+pas-1)//pas*pas,x1,pas):
    X=(x-x0)*k; d.line([(X,0),(X,q.height)],fill=(0,220,220),width=1); d.text((X+2,1),str(x),fill=(0,255,255),font=f)
for y in range((y0+pas-1)//pas*pas,y1,pas):
    Y=(y-y0)*k; d.line([(0,Y),(q.width,Y)],fill=(0,220,220),width=1); d.text((2,Y+1),str(y),fill=(255,255,0),font=f)
q.save(s,quality=92); print(s,q.size)
