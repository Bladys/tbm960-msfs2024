import numpy as np
from PIL import Image
np.set_printoptions(suppress=True,precision=1,linewidth=200)
R='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/'
im=np.array(Image.open(R+'photos_videos/TBM940_D-FBNV_2025-09-24_dessous_train_sorti_4032.jpg').convert('RGB')).astype(float); g=im.mean(2)
def s(a,x,y):
    x0=np.floor(x).astype(int); y0=np.floor(y).astype(int); fx=x-x0; fy=y-y0
    return a[y0,x0]*(1-fx)*(1-fy)+a[y0,x0+1]*fx*(1-fy)+a[y0+1,x0]*(1-fx)*fy+a[y0+1,x0+1]*fx*fy
# direction de la tige : maximise la nettete du profil moyen (y 1880..1924)
best=None
for deg in np.arange(3,16,.25):
    t=np.radians(deg); u=np.arange(-26,27,.5); L=np.arange(-22,23,1.)
    X=2279+u[:,None]*np.cos(t)+L[None]*np.sin(t)*-1*-1*0; 
    # axe tige : (sin t, -cos t) vers le haut ; travers : (cos t, sin t)
    X=2279+u[:,None]*np.cos(t)+L[None]*np.sin(t); Y=1902+u[:,None]*np.sin(t)-L[None]*np.cos(t)
    p=s(g,X,Y); m=p.mean(1); sc=(np.gradient(m)**2).sum(); 
    if best is None or sc>best[0]: best=(sc,deg,u,m,p.std(1))
print('angle tige/verticale image',best[1]); 
for a,b in zip(best[2],best[3]): print('%.1f:%.0f'%(a,b),end='  ')
print()
