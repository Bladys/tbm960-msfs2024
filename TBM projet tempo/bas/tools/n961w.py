import sys,os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from widths import *
g=gray(load(f('63ocux')))
c=circle(g,4703.3,2681.7,85,115,0,list(range(5,176,3)))
print('tyre circle (upper half) cx %.2f cy %.2f R %.2f n %d/%d res %.2f'%c)
cx,cy,R=c[:3]; mm=361/(2*R); print('mm/px for 361 mm: %.4f'%mm)
# subpixel widths perpendicular to the axis at several heights above the axle
for up in range(200,470,6):
    u,v=profile(g,cx,cy,17.25,up/mm,75/mm*1.4,n=5)
    k=np.gradient(np.convolve(v,np.ones(5)/5,'same')); k[:6]=0; k[-6:]=0
    idx=[i for i in range(6,len(k)-6) if abs(k[i])>=np.abs(k[i-5:i+6]).max()-1e-9 and abs(k[i])>1.6]
    print(up,' '.join('%+.0f%s%.1f'%(u[i]*mm,'/' if k[i]>0 else '\\',abs(k[i])) for i in idx))
