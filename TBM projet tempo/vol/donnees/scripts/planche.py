# planche.py sortie.png dpi page page ... : pages du PIM cote a cote (controle visuel)
import sys, warnings
warnings.filterwarnings('ignore')
import pymupdf
from PIL import Image
doc=pymupdf.open(r'H:/TBM 980/TBM 960/TBM projet tempo/refs/pim960/pim960.pdf')
ims=[]
for n in map(int,sys.argv[3:]):
    p=doc[n-1]; r=p.rect
    clip=pymupdf.Rect(r.x0+18,r.y0+48,r.x1-18,r.y1-32)
    x=p.get_pixmap(dpi=int(sys.argv[2]),clip=clip)
    ims.append(Image.frombytes('RGB',(x.width,x.height),x.samples))
W=sum(i.width for i in ims)+8*(len(ims)-1);H=max(i.height for i in ims)
o=Image.new('RGB',(W,H),(255,0,0));x=0
for i in ims: o.paste(i,(x,0));x+=i.width+8
o.save(sys.argv[1]);print(o.size,doc[0].rect)
