# robust honeycomb pitch: fit the lattice frequencies in the straightened tape by maximising the Fourier amplitude
import numpy as np, sys
from PIL import Image
from scipy.ndimage import gaussian_filter
im=np.asarray(Image.open(sys.argv[1]).convert('L'),float); x0,x1=int(sys.argv[2]),int(sys.argv[3])
a=im[10:-10,x0:x1]; a=a-gaussian_filter(a,25); a-=a.mean()
h,w=a.shape; win=np.outer(np.hanning(h),np.hanning(w)); a=a*win
yy=np.arange(h); xx=np.arange(w)
def amp(fx,fy): return abs((a*np.exp(-2j*np.pi*fx*xx)[None,:]).sum(1)@np.exp(-2j*np.pi*fy*yy))
# expected flat-top hexagons: vertical frequency 1/p (fx=0), and mixed (fx=1/(2c), fy=1/(2p))
def refine(fx,fy,sx,sy,n=5):
    for _ in range(n):
        gx=fx+np.linspace(-sx,sx,15); gy=fy+np.linspace(-sy,sy,15)
        A=np.array([[amp(u,v) for v in gy] for u in gx]); i,j=np.unravel_index(A.argmax(),A.shape); fx,fy=gx[i],gy[j]; sx/=4; sy/=4
    return fx,fy,A.max()
p0=float(sys.argv[4]); c0=float(sys.argv[5])
v=refine(0,1/p0,0.0005,0.004); m=refine(1/(2*c0),1/(2*p0),0.002,0.003); k=refine(1/(2*c0),-1/(2*p0),0.002,0.003)
cx=1/(m[0]+k[0]); cyv=1/v[1]; cym=1/(m[1]-k[1])
print('vertical pitch px',round(cyv,2),round(cym,2),'column spacing px',round(cx,2))
for c in (cyv,cym): print('  tape width in length px',round(300*(cx/(np.sqrt(3)/2))/c,1))
