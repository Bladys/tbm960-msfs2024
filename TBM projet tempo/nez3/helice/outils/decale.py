# decalage entre photo et rendu, par correlation, autour de points donnes : python decale.py nom x,y,demi_l,demi_h ...
import sys, numpy as np
from PIL import Image
from scipy import ndimage as ND
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/helice/vues/ph/"
nom=sys.argv[1]; e=4
A=np.asarray(Image.open(D+nom+"_ph.png").convert("RGB")).astype(float); B=np.asarray(Image.open(D+nom+"_nv.png").convert("RGB")).astype(float)
def g(I):
    r=[]
    for i in range(3):
        s=ND.gaussian_filter(I[...,i],1.2); r.append(np.hypot(ND.sobel(s,0),ND.sobel(s,1)))
    return np.max(r,0)
GA,GB=g(A),g(B)
for a in sys.argv[2:]:
    x,y,l,h=[int(v) for v in a.split(",")]
    P=ND.zoom(GA[y-h:y+h,x-l:x+l],e,order=1); best=None; m=24
    Q=ND.zoom(GB[max(0,y-h-m):y+h+m,max(0,x-l-m):x+l+m],e,order=1); p=(P-P.mean())/P.std()
    from numpy.fft import rfft2,irfft2
    s=[Q.shape[0]+P.shape[0],Q.shape[1]+P.shape[1]]; c=irfft2(rfft2(Q,s)*np.conj(rfft2(p,s)),s)[:Q.shape[0]-P.shape[0]+1,:Q.shape[1]-P.shape[1]+1]
    u=np.ones(P.shape); q1=irfft2(rfft2(Q,s)*np.conj(rfft2(u,s)),s)[:c.shape[0],:c.shape[1]]; q2=irfft2(rfft2(Q*Q,s)*np.conj(rfft2(u,s)),s)[:c.shape[0],:c.shape[1]]
    n=P.size; v=np.sqrt(np.maximum(q2-q1**2/n,1e-6)); k=c/v/np.sqrt(n); i=np.unravel_index(k.argmax(),k.shape)
    dy,dx=i[0]/e-min(m,y-h),i[1]/e-min(m,x-l); print("%s (%d,%d) : rendu - photo = %+.2f px en x, %+.2f px en y, soit %+.2f / %+.2f in ; correlation %.2f"%(nom,x,y,dx,dy,dx/30.86,dy/30.86,k.max()))
