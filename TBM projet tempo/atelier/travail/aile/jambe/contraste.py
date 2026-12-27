# agrandissement a contraste local (photo de reference, lecture seule)
import sys, numpy as np, redresse as rd
from PIL import Image, ImageFilter, ImageDraw
x0,y0,x1,y1,z=map(float,sys.argv[1:6]); o=sys.argv[6]; src=sys.argv[7] if len(sys.argv)>7 else 'photos/daher_trappe_basse_b.jpg'
im=Image.open(rd.D+src).convert('L'); m=8; im=im.crop((int(x0)-m,int(y0)-m,int(x1)+m,int(y1)+m)); A=np.asarray(im,float)
def fl(A,r): return np.asarray(Image.fromarray(A.astype(np.float32),'F').filter(ImageFilter.GaussianBlur(r)),float) if False else None
import scipy.ndimage as nd
B=nd.gaussian_filter(A,1.0); g=nd.gaussian_filter(A,22); s=np.sqrt(nd.gaussian_filter((A-g)**2,22))+4; C=np.clip(128+70*(B-g)/s,0,255)[m:-m,m:-m]
im=Image.fromarray(C.astype(np.uint8)).resize((int((x1-x0)*z),int((y1-y0)*z)),Image.BICUBIC).convert('RGB'); d=ImageDraw.Draw(im); p=10
for k in range(int(x0//p+1)*p,int(x1)+1,p): X=(k-x0)*z; d.line([(X,0),(X,6)],fill=(255,0,0)); d.text((X+2,2),str(k),fill=(255,0,0))
for k in range(int(y0//p+1)*p,int(y1)+1,p): Y=(k-y0)*z; d.line([(0,Y),(6,Y)],fill=(255,0,0)); d.text((8,Y-5),str(k),fill=(255,0,0))
im.save(o); print(o,im.size)
