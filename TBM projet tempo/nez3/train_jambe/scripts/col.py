import sys
from PIL import Image
# col.py sortie zoom  img:x0,y0,x1,y1 ...  : recadre, agrandit et met cote a cote
out,z=sys.argv[1],float(sys.argv[2]); L=[]
for a in sys.argv[3:]:
    f,b=a.rsplit("@",1); im=Image.open(f).convert("RGB"); b=[int(float(v)) for v in b.split(",")] if b!="tout" else [0,0,*im.size]
    c=im.crop(b); L.append(c.resize((round(c.width*z),round(c.height*z)),Image.LANCZOS))
H=max(i.height for i in L); w=sum(i.width for i in L)+8*(len(L)-1); o=Image.new("RGB",(w,H),(255,0,255)); x=0
for i in L: o.paste(i,(x,0)); x+=i.width+8
o.save(out); print(out,o.size)
