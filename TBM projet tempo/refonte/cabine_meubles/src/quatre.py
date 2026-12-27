# quatre images sur une planche de travail : quatre.py <sortie.jpg> a.png b.png c.png d.png
import sys
from PIL import Image
im=[Image.open(f).convert("RGB") for f in sys.argv[2:]]; n=len(im); im=[x.resize((1000,round(1000*x.height/x.width))) for x in im]; h=max(x.height for x in im)
c=Image.new("RGB",(2000 if n>1 else 1000,h*((n+1)//2)))
for i,x in enumerate(im): c.paste(x,(i%2*1000,i//2*h))
c.save(sys.argv[1],quality=88)
