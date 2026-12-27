"""planche d'images : pl.py <sortie> <colonnes> <largeur> image[:x0,y0,x1,y1] ..."""
import sys,os; from PIL import Image, ImageDraw
out,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); ims=[]
for f in sys.argv[4:]:
    c=None
    if "@" in f: f,c=f.split("@")
    if not os.path.exists(f): print("absent",f); continue
    im=Image.open(f).convert("RGB")
    if c: im=im.crop(tuple(int(float(v)*(im.width if i%2==0 else im.height)) if float(v)<=1 else int(v) for i,v in enumerate(c.split(","))))
    im=im.resize((w,int(im.height*w/im.width)),Image.LANCZOS); ImageDraw.Draw(im).text((6,6),os.path.basename(f),fill=(255,0,0)); ims.append(im)
rows=[ims[i:i+cols] for i in range(0,len(ims),cols)]; H=[max(i.height for i in r) for r in rows]; S=Image.new("RGB",(w*cols,sum(H))); y=0
for r,h in zip(rows,H):
    for k,i in enumerate(r): S.paste(i,(k*w,y))
    y+=h
S.save(out,quality=92); print(out,S.size)
