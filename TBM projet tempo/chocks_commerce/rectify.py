import numpy as np, sys
from PIL import Image
src,out=sys.argv[1],sys.argv[2]; q=np.array(eval(sys.argv[3]),float); W,H=int(sys.argv[4]),int(sys.argv[5])
# q: image points of TL,TR,BR,BL of the target rectangle
d=np.array([(0,0),(W,0),(W,H),(0,H)],float)
A=[]; b=[]
for (x,y),(u,v) in zip(d,q):
    A.append([x,y,1,0,0,0,-u*x,-u*y]); b.append(u); A.append([0,0,0,x,y,1,-v*x,-v*y]); b.append(v)
h=np.linalg.solve(np.array(A),np.array(b))
im=Image.open(src).convert('RGB').transform((W,H),Image.PERSPECTIVE,tuple(h),Image.BICUBIC); im.save(out); print(im.size)
