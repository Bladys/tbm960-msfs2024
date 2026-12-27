import sys,fitz,os
from PIL import Image
out=sys.argv[1]; ims=[]
for p in sys.argv[2:]:
    d=fitz.open(p); tag=os.path.basename(p)[-10:-4]
    print(tag,d.page_count,(d.metadata or {}).get('title'))
    for i in range(min(d.page_count,14)):
        px=d[i].get_pixmap(dpi=60); im=Image.frombytes('RGB',(px.width,px.height),px.samples); ims.append(im)
W,H=330,460; n=6; rows=(len(ims)+n-1)//n
o=Image.new('RGB',(W*n,H*rows),(60,60,60))
for k,im in enumerate(ims):
    im.thumbnail((W-6,H-6)); o.paste(im,((k%n)*W+3,(k//n)*H+3))
o.save(out,quality=85); print(o.size,len(ims))
