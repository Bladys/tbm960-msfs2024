import glob, os
from PIL import Image, ImageDraw
N=sorted({os.path.basename(f)[4:-6] for f in glob.glob("vues/rev_*_a.png")}); W,H=640,int(640*.72); pp=6
for p in range(0,len(N),pp):
    g=N[p:p+pp]; o=Image.new("RGB",(2*(2*W+8),3*(H+4)),(255,0,0)); d=ImageDraw.Draw(o)
    for i,n in enumerate(g):
        x,y=(i%2)*(2*W+8),(i//2)*(H+4)
        for j,s in enumerate("ab"): o.paste(Image.open("vues/rev_%s_%s.png"%(n,s)).convert("RGB"),(x+j*W,y))
        d.text((x+6,y+4),n,fill=(255,255,0))
    o=o.resize((o.width*78//100,o.height*78//100),Image.LANCZOS); o.save("vues/planche_%d.jpg"%(p//pp),quality=88); print(p//pp,g,o.size)
