import sys
from PIL import Image
import numpy as np
Image.MAX_IMAGE_PIXELS=None
a=np.asarray(Image.open(sys.argv[1]).convert("L")).astype(float)
def row(y,x0,x1,h=3,th=12):
    p=a[y-h:y+h+1,x0:x1].mean(0); g=np.gradient(np.convolve(p,np.ones(3)/3,"same"))
    out=[]
    i=1
    while i<len(g)-1:
        if abs(g[i])>th and abs(g[i])>=abs(g[i-1]) and abs(g[i])>=abs(g[i+1]):
            # subpixel by parabola
            y0,y1,y2=abs(g[i-1]),abs(g[i]),abs(g[i+1]); d=(y0-y2)/(2*(y0-2*y1+y2)+1e-9)
            out.append((round(x0+i+d,1),round(float(g[i]),0)))
        i+=1
    return out
def col(x,y0,y1,h=3,th=12):
    p=a[y0:y1,x-h:x+h+1].mean(1); g=np.gradient(np.convolve(p,np.ones(3)/3,"same"))
    out=[]
    for i in range(1,len(g)-1):
        if abs(g[i])>th and abs(g[i])>=abs(g[i-1]) and abs(g[i])>=abs(g[i+1]): out.append((y0+i,round(float(g[i]),0)))
    return out
for q in sys.argv[2:]:
    k,b,c,d=q.split(",")[:4]; th=float(q.split(",")[4]) if q.count(",")>3 else 12
    print(q,(row if k=="r" else col)(int(b),int(c),int(d),3,th))
