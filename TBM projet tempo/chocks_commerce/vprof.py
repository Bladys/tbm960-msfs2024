# positions of ribs on one half side of the recovered section (origin = middle of the side, s along the side, h outward)
import numpy as np, sys
D=sys.argv[1]; q=np.load(D+'/vmean.npy'); K=167/170; q=q*K
print('W,H',np.ptp(q[:,0]).round(1),np.ptp(q[:,1]).round(1),'bottom z from centre',q[:,1].min().round(1),'top',q[:,1].max().round(1))
# bottom side : h = -(z) , s = x>0 half
N=len(q); a=np.arctan2(q[:,0],-q[:,1]); o=np.argsort(a); a,qq=a[o],q[o]; m=(a>=-1e-6)&(a<=np.pi/3+1e-6); p=qq[m]; flat=-p[0,1]
s=p[:,0]; h=-p[:,1]
from scipy.interpolate import interp1d
L=np.r_[0,np.cumsum(np.hypot(np.diff(s),np.diff(h)))]
u=np.arange(0,L[-1],0.25); S=np.interp(u,L,s); H=np.interp(u,L,h)
# distance to centre and local extremes of curvature : use offset from a 12 mm smoothed curve
def sm(v,w): k=np.ones(w)/w; e=np.r_[v[w:0:-1],v,v[-2:-w-2:-1]]; return np.convolve(e,k,'same')[w:-w]
# offset normal to the smoothed curve
from scipy.ndimage import gaussian_filter1d as g
S0,H0=g(S,24,mode='nearest'),g(H,24,mode='nearest'); tx,ty=np.gradient(S0),np.gradient(H0); l=np.hypot(tx,ty); nx,ny=-ty/l,tx/l
off=(S-S0)*nx+(H-H0)*ny
if off[0]>0 and h[0]<h[len(h)//2]: pass
ext=[]
for i in range(6,len(off)-6):
    w=off[i-6:i+7]
    if off[i]==w.max(): ext.append(('crest',i))
    if off[i]==w.min(): ext.append(('valley',i))
print('distance of the flat from the centre',flat.round(1))
for k,i in ext: print(k,'s',S[i].round(1),'h',H[i].round(1),'offset',off[i].round(2),'arc',u[i].round(1),'angle from centre',np.degrees(np.arctan2(S[i],H[i])).round(1),'radius',np.hypot(S[i],H[i]).round(1))
print('contour s,h:',' '.join(f'({x:.1f},{y:.1f})' for x,y in zip(S[::6],H[::6])))
