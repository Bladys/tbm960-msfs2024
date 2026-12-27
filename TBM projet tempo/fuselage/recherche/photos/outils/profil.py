# profil.py image x0 x1 y0 y1 seuil : for a picture on light ground, first/last dark pixel per column step
import sys, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
p,x0,x1,y0,y1,s,step=sys.argv[1],*map(int,sys.argv[2:8])
im=Image.open(p)
if im.mode in("RGBA","LA"):
    bg=Image.new("RGBA",im.size,(255,255,255,255)); bg.alpha_composite(im.convert("RGBA")); im=bg
g=np.asarray(im.convert("L")).astype(int)[y0:y1,x0:x1]
print("size",im.size)
m=g<s
xs=np.nonzero(m.any(0))[0]; ys=np.nonzero(m.any(1))[0]
print("bbox x",xs.min()+x0,xs.max()+x0,"y",ys.min()+y0,ys.max()+y0)
for x in range(0,x1-x0,step):
    c=np.nonzero(m[:,x])[0]
    if len(c): print(x+x0,c.min()+y0,c.max()+y0,end=" | ")
print()
