# parnum.py out.jpg cellwidth cols n1 n2 ...   (numbers of liste_images.txt)
import sys,os
from PIL import Image, ImageDraw, ImageFont
T=r"C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc5\tool-results"
o=r"C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\fuselage\recherche\portes"
L=open(os.path.join(o,'liste_images.txt')).read().split('\n')
out,w,c=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); ims=[]
f=ImageFont.truetype("arial.ttf",20)
for n in map(int,sys.argv[4:]):
    im=Image.open(os.path.join(T,L[n])).convert('RGB'); s=im.size
    im=im.resize((w,int(im.height*w/im.width)),Image.LANCZOS); d=ImageDraw.Draw(im); t=f'{n} {s[0]}x{s[1]}'
    d.rectangle([0,0,d.textlength(t,font=f)+8,24],fill=(0,0,0)); d.text((4,1),t,fill=(255,255,0),font=f); ims.append(im)
rows=[ims[i:i+c] for i in range(0,len(ims),c)]
H=sum(max(i.height for i in r) for r in rows); S=Image.new('RGB',(w*c,H)); y=0
for r in rows:
    x=0
    for i in r: S.paste(i,(x,y)); x+=w
    y+=max(i.height for i in r)
S.save(os.path.join(o,out),quality=92); print(out,S.size)
