import sys,numpy as np
from PIL import Image
a=np.array(Image.open(sys.argv[1]).convert('L'))>127
H,W=a.shape
print(W,H,a.sum())
# exclude caption at bottom : rows > 3200
b=a[:3100]
ys,xs=np.nonzero(b)
print('bbox x',xs.min(),xs.max(),'y',ys.min(),ys.max())
def runs(col,lo=0,hi=None):
    c=col[lo:hi]
    r=[];i=0
    n=len(c)
    while i<n:
        if c[i]:
            j=i
            while j<n and c[j]: j+=1
            r.append((lo+i,lo+j-1)); i=j
        else: i+=1
    return r
for x in [int(v) for v in sys.argv[2].split(',')]:
    print(x,runs(b[:,x],int(sys.argv[3]),int(sys.argv[4])))
