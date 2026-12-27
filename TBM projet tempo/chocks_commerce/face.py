import numpy as np, sys
from PIL import Image, ImageDraw
src,out=sys.argv[1],sys.argv[2]; q=np.array(eval(sys.argv[3]),float); W,H=int(sys.argv[4]),int(sys.argv[5]); g=float(sys.argv[6])
# q: photo points of the band corners TL TR BR BL ; the band is placed in the output at x0..x1, y0..y1
x0,y0,x1,y1=eval(sys.argv[7])
d=np.array([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],float); A=[]; b=[]
for (x,y),(u,v) in zip(d,q):
    A.append([x,y,1,0,0,0,-u*x,-u*y]); b.append(u); A.append([0,0,0,x,y,1,-v*x,-v*y]); b.append(v)
h=np.linalg.solve(np.array(A),np.array(b))
im=Image.open(src).convert('RGB').transform((W,H),Image.PERSPECTIVE,tuple(h),Image.BICUBIC)
lut=[min(255,int(255*(i/255)**(1/g))) for i in range(256)]*3; im=im.point(lut); im.save(out); print(im.size)
