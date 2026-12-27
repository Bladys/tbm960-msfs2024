import sys, numpy as np
from PIL import Image
from scipy.signal import fftconvolve
A=np.asarray(Image.open(sys.argv[1]).convert("L"),float); c=Image.open(sys.argv[2]).convert("L"); best=[]
D=4; a=np.asarray(Image.fromarray(A.astype("uint8")).resize((A.shape[1]//D,A.shape[0]//D),Image.LANCZOS),float)
for s in (1,2,3,4,1.5,2.5,.75,.5):
    t=np.asarray(c.resize((max(8,int(c.width/s/D)),max(8,int(c.height/s/D))),Image.LANCZOS),float); 
    if t.shape[0]>=a.shape[0] or t.shape[1]>=a.shape[1]: continue
    t0=t-t.mean(); n=t.size; k=np.ones_like(t); m=fftconvolve(a,k,"valid")/n; v=np.maximum(fftconvolve(a*a,k,"valid")/n-m*m,1e-6); r=fftconvolve(a,t0[::-1,::-1],"valid")/n/np.sqrt(v)/t.std(); i=np.unravel_index(r.argmax(),r.shape); best.append((round(float(r.max()),3),s,int(i[1]*D),int(i[0]*D)))
print(sorted(best,reverse=True)[:4])
