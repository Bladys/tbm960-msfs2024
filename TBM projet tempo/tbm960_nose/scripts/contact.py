import sys
sys.path.append(r"C:\Users\Rays\AppData\Roaming\Python\Python315\site-packages")
import pymupdf, io
from PIL import Image, ImageDraw
# contact.py in.pdf out.png cols cellw first last
d = pymupdf.open(sys.argv[1]); cols=int(sys.argv[3]); cw=int(sys.argv[4]); a=int(sys.argv[5]); b=min(int(sys.argv[6]),len(d))
ims=[]
for i in range(a-1,b):
    p=d[i]; z=cw/p.rect.width
    pm=p.get_pixmap(matrix=pymupdf.Matrix(z,z))
    im=Image.open(io.BytesIO(pm.tobytes("png"))).convert("RGB")
    ImageDraw.Draw(im).text((5,5),str(i+1),fill=(255,0,0))
    ims.append(im)
h=max(i.height for i in ims); rows=(len(ims)+cols-1)//cols
W=Image.new("RGB",(cols*cw,rows*h),(255,255,255))
for k,im in enumerate(ims): W.paste(im,((k%cols)*cw,(k//cols)*h))
W.save(sys.argv[2]); print(W.size)
