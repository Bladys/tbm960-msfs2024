# zoomp.py sortie x0 y0 x1 y1 k image [image...] : recadrages empiles, graduations en pixels d'origine
import sys
from PIL import Image, ImageDraw, ImageFont
fo=ImageFont.truetype("arial.ttf",15); b=tuple(int(v) for v in sys.argv[2:6]); k=float(sys.argv[6]); L=[]
for f in sys.argv[7:]:
    f="../../recherche/photos/vues/guide_p17.png" if f=="p17" else f; im=Image.open(f).convert("RGB").crop(b).resize((int((b[2]-b[0])*k),int((b[3]-b[1])*k)),Image.BICUBIC); d=ImageDraw.Draw(im); s=20 if k>3 else 50
    for x in range((b[0]//s+1)*s,b[2],s): d.line([((x-b[0])*k,0),((x-b[0])*k,8)],fill=(255,0,0)); d.text(((x-b[0])*k+2,8),str(x),fill=(255,40,0),font=fo)
    for y in range((b[1]//s+1)*s,b[3],s): d.line([(0,(y-b[1])*k),(8,(y-b[1])*k)],fill=(0,90,255)); d.text((10,(y-b[1])*k-8),str(y),fill=(0,60,255),font=fo)
    L.append(im)
cote=L[0].width<L[0].height*1.3; W=Image.new("RGB",(sum(i.width+8 for i in L),L[0].height) if cote else (L[0].width,sum(i.height+8 for i in L))); o=0
for i in L: W.paste(i,(o,0) if cote else (0,o)); o+=(i.width if cote else i.height)+8
W.save(sys.argv[1],quality=90); print(W.size)
