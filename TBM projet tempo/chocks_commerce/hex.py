# measure the honeycomb lattice of the straightened tape by 2D autocorrelation
import numpy as np, sys
from PIL import Image
im=np.asarray(Image.open(sys.argv[1]).convert('L'),float); x0,x1=int(sys.argv[2]),int(sys.argv[3])
a=im[12:-12,x0:x1]
from scipy.ndimage import gaussian_filter
a=a-gaussian_filter(a,30); a=a-a.mean()
F=np.fft.rfft2(a,s=(2*a.shape[0],2*a.shape[1])); ac=np.fft.irfft2(np.abs(F)**2); ac/=ac[0,0]
# normalise for the overlap
h,w=a.shape
def best(cy,cx,r=8):
    b=None
    for dy in range(cy-r,cy+r+1):
        for dx in range(cx-r,cx+r+1):
            if abs(dy)>=h or abs(dx)>=w: continue
            v=ac[dy%ac.shape[0],dx%ac.shape[1]]*(h*w)/((h-abs(dy))*(w-abs(dx)))
            if b is None or v>b[0]: b=(v,dy,dx)
    return b
print('same column', best(48,0)); 
for k in (1,2,4): print('two columns x',k,best(0,71*k,10))
print('diagonal',best(24,35))
b=best(0,71*4,12); cx=b[2]/8; v=best(48,0)[1]; v2=best(96,0,8)[1]/2
print('column spacing px',cx,'vertical pitch px',v,v2)
p=cx/ (np.sqrt(3)/2); print('pitch if regular, in length px',p,'-> tape aspect: 300 px of width correspond to',300*p/v2,'length px')
