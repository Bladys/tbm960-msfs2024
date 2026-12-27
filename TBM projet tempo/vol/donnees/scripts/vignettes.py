# vignettes.py fichier.pdf sortie.png dpi col page... : planche de pages d'un PDF (documents scannes)
import sys, warnings
warnings.filterwarnings('ignore')
import pymupdf
from PIL import Image
d=pymupdf.open(sys.argv[1]); dpi=int(sys.argv[3]); nc=int(sys.argv[4]); ims=[]
pages=[]
for a in sys.argv[5:]:
    if '-' in a: i,j=map(int,a.split('-')); pages+=list(range(i,j+1))
    else: pages.append(int(a))
for n in pages:
    if n>len(d): continue
    x=d[n-1].get_pixmap(dpi=dpi); ims.append(Image.frombytes('RGB',(x.width,x.height),x.samples))
w=max(i.width for i in ims);h=max(i.height for i in ims); nl=(len(ims)+nc-1)//nc
o=Image.new('RGB',(nc*(w+4),nl*(h+4)),(255,0,0))
for k,i in enumerate(ims): o.paste(i,((k%nc)*(w+4),(k//nc)*(h+4)))
o.save(sys.argv[2]); print(len(d),o.size)
