# TBM 940 D-FBNV 2025-09-24 (4032x2688) : jante et pneu de la roue GAUCHE vue de l'interieur, train sorti
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
np.set_printoptions(suppress=True,precision=2,linewidth=170)
R='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/'
im=np.array(Image.open(R+'photos_videos/TBM940_D-FBNV_2025-09-24_dessous_train_sorti_4032.jpg').convert('RGB')).astype(float)
g=im.mean(2); gs=gaussian_filter(g,.7)
def s(a,x,y):
    x0=np.floor(x).astype(int); y0=np.floor(y).astype(int); fx=x-x0; fy=y-y0
    return a[y0,x0]*(1-fx)*(1-fy)+a[y0,x0+1]*fx*(1-fy)+a[y0+1,x0]*(1-fx)*fy+a[y0+1,x0+1]*fx*fy
def ell(P):
    m=P.mean(0); x=(P[:,0]-m[0])/50; y=(P[:,1]-m[1])/50; M=np.c_[x*x,x*y,y*y,x,y,np.ones_like(x)]; ok=np.ones(len(P),bool)
    for _ in range(10):
        a,b,c,d,e,f=np.linalg.svd(M[ok])[2][-1]; F=a*x*x+b*x*y+c*y*y+d*x+e*y+f; r=F/np.hypot(2*a*x+b*y+d,b*x+2*c*y+e)*50; ok=np.abs(r)<max(.8,2.5*np.median(np.abs(r[ok])))
    c0=np.linalg.solve(np.array([[2*a,b],[b,2*c]]),[-d,-e]); F0=a*c0[0]**2+b*c0[0]*c0[1]+c*c0[1]**2+d*c0[0]+e*c0[1]+f; w,V=np.linalg.eigh(np.array([[a,b/2],[b/2,c]]))
    return c0*50+m,np.sqrt(-F0/w)*50,V.T,ok.sum(),np.sqrt((r[ok]**2).mean()),ok
# jante : anneau clair, bord exterieur = gradient negatif le plus externe
c=np.array([2260.3,2029.3]); P=[]
for t in np.radians(np.arange(0,360,4)):
    r=np.arange(34,45,.2); v=s(gs,c[0]+r*np.cos(t),c[1]+r*np.sin(t)); d=np.gradient(v,.2); i=np.argmin(d); P.append((c[0]+r[i]*np.cos(t),c[1]+r[i]*np.sin(t)))
P=np.array(P); print('jante',*ell(P)[:5])
# pneu : bord exterieur sombre -> clair (ciel ou trappe)
c=np.array([2263.5,2035.5]); P=[]
for t in np.radians(np.arange(0,360,4)):
    r=np.arange(62,80,.2); v=s(gs,c[0]+r*np.cos(t),c[1]+r*np.sin(t)); d=np.gradient(v,.2); i=np.argmax(d); P.append((c[0]+r[i]*np.cos(t),c[1]+r[i]*np.sin(t)))
P=np.array(P); e=ell(P); print('pneu',*e[:5]); print(np.c_[np.arange(0,360,4),P,e[5]][::3])
# tige chromee : bords sur des lignes
for y in range(1876,1930,6):
    x=np.arange(2255,2306,.25); v=s(gs,x,np.full_like(x,y)); d=np.gradient(v,.25); print(y,'profil',np.round(v[::4],0))
