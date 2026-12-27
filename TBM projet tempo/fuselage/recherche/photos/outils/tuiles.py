import sys
from PIL import Image, ImageDraw
# usage: tuiles.py image out largeur "nom|x0|y0|x1|y1|pas" ...
im=Image.open(sys.argv[1]).convert("RGB"); W=int(sys.argv[3]); ts=[]
for s in sys.argv[4:]:
    n,x0,y0,x1,y1,st=s.split("|"); b=tuple(map(int,(x0,y0,x1,y1))); st=int(st); k=W/(b[2]-b[0])
    c=im.crop(b).resize((W,int((b[3]-b[1])*k)),Image.LANCZOS); d=ImageDraw.Draw(c)
    for x in range((b[0]//st+1)*st,b[2],st): d.line([((x-b[0])*k,0),((x-b[0])*k,c.height)],fill=(255,0,0)); d.text(((x-b[0])*k+2,2),str(x),fill=(255,255,0),stroke_width=1,stroke_fill=(0,0,0))
    for y in range((b[1]//st+1)*st,b[3],st): d.line([(0,(y-b[1])*k),(c.width,(y-b[1])*k)],fill=(255,0,0)); d.text((2,(y-b[1])*k+2),str(y),fill=(255,255,0),stroke_width=1,stroke_fill=(0,0,0))
    d.text((W//2,2),n,fill=(0,255,255),stroke_width=1,stroke_fill=(0,0,0)); ts.append(c)
rows=[ts[i:i+3] for i in range(0,len(ts),3)]; H=sum(max(t.height for t in r)+6 for r in rows); o=Image.new("RGB",(W*3+12,H),(40,40,40)); y=0
for r in rows:
    x=0
    for t in r: o.paste(t,(x,y)); x+=W+6
    y+=max(t.height for t in r)+6
o.save(sys.argv[2]); print(o.size)
