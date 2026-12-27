# usage: pl.py out.jpg largeur colonnes fichier=etiquette ...
from PIL import Image, ImageDraw, ImageFont
import sys, os
T=r"C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc5\tool-results"
o=r"C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\fuselage\recherche\portes"
out,w,cols=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
ims=[]
try: ft=ImageFont.truetype("arial.ttf",18)
except: ft=None
for a in sys.argv[4:]:
    f,_,lab=a.partition('=')
    p=f if os.path.isabs(f) else os.path.join(T,f)
    im=Image.open(p).convert('RGB'); s=im.size; r=w/im.width; im=im.resize((w,int(im.height*r)),Image.LANCZOS)
    d=ImageDraw.Draw(im); t=f"{lab or f} {s[0]}x{s[1]}"; d.rectangle((0,0,8+10*len(t),22),fill=(0,0,0)); d.text((4,1),t,fill=(255,255,0),font=ft); ims.append(im)
rows=[ims[i:i+cols] for i in range(0,len(ims),cols)]
H=sum(max(i.height for i in r) for r in rows)
S=Image.new('RGB',(w*cols,H),(255,255,255)); y=0
for r in rows:
    x=0
    for i in r: S.paste(i,(x,y)); x+=w
    y+=max(i.height for i in r)
S.save(os.path.join(o,out),quality=90); print(out,S.size)
