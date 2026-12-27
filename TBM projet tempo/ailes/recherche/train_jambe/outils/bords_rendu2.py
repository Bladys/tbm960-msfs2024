import sys, numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter
im=np.array(Image.open(sys.argv[1]).convert('RGB')).astype(float); g=im.mean(2)
hp=np.abs(g-uniform_filter(g,3))
tex=uniform_filter(hp,(5,5))
def samp(a,x,y):
    x0=np.floor(x).astype(int); y0=np.floor(y).astype(int); fx=x-x0; fy=y-y0
    return (a[y0,x0]*(1-fx)*(1-fy)+a[y0,x0+1]*fx*(1-fy)+a[y0+1,x0]*(1-fx)*fy+a[y0+1,x0+1]*fx*fy)
c2=np.array([1452.,816.]); out=[]
for td in list(range(44,214,3)):
    t=np.radians(td); r=np.arange(150,225,.5)
    # moyenne angulaire du signal texture autour de t (+-1.2 deg) pour lisser
    v=np.zeros_like(r)
    for dt in np.radians(np.linspace(-1.2,1.2,7)):
        v+=samp(tex,c2[0]+r*np.cos(t+dt),c2[1]+r*np.sin(t+dt))/7
    # meilleur seuil en marche : maximise separation (niveau interieur bas -> exterieur haut)
    best=None
    for i in range(12,len(r)-12):
        a=v[max(0,i-24):i].mean(); b=v[i:i+24].mean(); s=b-a
        if best is None or s>best[0]: best=(s,i)
    out.append((td,r[best[1]],c2[0]+r[best[1]]*np.cos(t),c2[1]+r[best[1]]*np.sin(t),best[0]))
out=np.array(out); np.set_printoptions(suppress=True,precision=2,linewidth=160); print(out)
np.save(sys.argv[2],out)
