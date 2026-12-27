import numpy as np, sys
from PIL import Image
from scipy.ndimage import gaussian_filter
f,x0,x1,p0,c0=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5])
im=np.asarray(Image.open(f).convert('L'),float); a=im[12:-12,x0:x1]; a=a-gaussian_filter(a,30); a-=a.mean()
F=np.fft.rfft2(a,s=(2*a.shape[0],2*a.shape[1])); ac=np.fft.irfft2(np.abs(F)**2); ac/=ac[0,0]; h,w=a.shape
def sub(cy,cx,r):
    b=None
    for dy in range(int(cy-r),int(cy+r)+1):
        for dx in range(int(cx-r),int(cx+r)+1):
            if abs(dy)>=h-20 or abs(dx)>=w: continue
            v=ac[dy%ac.shape[0],dx%ac.shape[1]]*(h*w)/((h-abs(dy))*(w-abs(dx)))
            if b is None or v>b[0]: b=(v,dy,dx)
    v,dy,dx=b
    g=lambda y,x: ac[y%ac.shape[0],x%ac.shape[1]]*(h*w)/((h-abs(y))*(w-abs(x)))
    def par(m,c,p): d=(m-2*c+p); return 0 if d==0 else 0.5*(m-p)/d
    return v,dy+par(g(dy-1,dx),v,g(dy+1,dx)),dx+par(g(dy,dx-1),v,g(dy,dx+1))
c=[]; 
for k in (2,4,6):
    v,dy,dx=sub(0,2*c0*k/2*1.0,6) if k==2 else sub(0,c[-1]*k,8)
    c.append(dx/k)
P=[]; 
for k in (1,2,3):
    v,dy,dx=sub(p0*k if k==1 else P[-1]*k,0,6); P.append(dy/k)
print(f.split('/')[-1],x0,x1,'column spacing',np.round(c,2),'vertical pitch',np.round(P,2),'-> tape width',[round(300/q*c[-1]/(np.sqrt(3)/2)/10,1) for q in P],'mm ; cell pitch mm',round(c[-1]/(np.sqrt(3)/2)/10,2))
