# photo Daher b : bord exterieur de la jante (clair -> sombre) et contour du pneu (sombre -> clair)
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
np.set_printoptions(suppress=True,precision=2,linewidth=170)
D='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe'
g=np.array(Image.open(D+'/photos/daher_trappe_basse_b.jpg').convert('RGB')).astype(float).mean(2); gs=gaussian_filter(g,1.0)
def s(a,x,y):
    x0=np.floor(x).astype(int); y0=np.floor(y).astype(int); fx=x-x0; fy=y-y0
    return a[y0,x0]*(1-fx)*(1-fy)+a[y0,x0+1]*fx*(1-fy)+a[y0+1,x0]*(1-fx)*fy+a[y0+1,x0+1]*fx*fy
# jante : ellipse approchee centre (805,762) demi-axes 51.5,113 ; recherche dans +-9 % de la gradient radial le plus negatif
c=np.array([805.,762.]); A,B=51.8,113.5; tilt=np.radians(-6)
rim=[]
for t in np.radians(np.arange(0,360,3)):
    ex,ey=A*np.cos(t),B*np.sin(t); u=np.array([ex*np.cos(tilt)-ey*np.sin(tilt),ex*np.sin(tilt)+ey*np.cos(tilt)])
    k=np.arange(.86,1.14,.004); v=s(gs,c[0]+k*u[0],c[1]+k*u[1]); d=np.gradient(v)
    i=np.argmin(d); rim.append((np.degrees(t),k[i],c[0]+k[i]*u[0],c[1]+k[i]*u[1],d[i]))
rim=np.array(rim)
# ajuste une conique robuste
def conic(P):
    x=(P[:,0]-805)/100; y=(P[:,1]-762)/100; M=np.c_[x*x,x*y,y*y,x,y,np.ones_like(x)]; v=np.linalg.svd(M)[2][-1]
    return v
def r_conic(v,P):
    x=(P[:,0]-805)/100; y=(P[:,1]-762)/100; a,b,cc,d,e,f=v; F=a*x*x+b*x*y+cc*y*y+d*x+e*y+f; gx=2*a*x+b*y+d; gy=b*x+2*cc*y+e; return F/np.hypot(gx,gy)*100
P=rim[:,2:4]; m=np.ones(len(P),bool)
for _ in range(8):
    v=conic(P[m]); r=r_conic(v,P); m=np.abs(r)<max(1.0,2.5*np.median(np.abs(r[m])))
a,b,cc,d,e,f=v; Mx=np.array([[2*a,b],[b,2*cc]]); c0=np.linalg.solve(Mx,[-d,-e]); F0=a*c0[0]**2+b*c0[0]*c0[1]+cc*c0[1]**2+d*c0[0]+e*c0[1]+f
w,V=np.linalg.eigh(np.array([[a,b/2],[b/2,cc]])); ax=np.sqrt(-F0/w)*100
print('jante : centre',c0*100+[805,762],'demi-axes',ax,'directions',V.T.round(3),'n',m.sum(),'rms %.2f'%np.sqrt((r[m]**2).mean()))
np.save(D+'/outils/b_jante.npy',P[m])
# pneu : contour exterieur, rayon depuis (866,757)
c=np.array([866.,757.]); out=[]
for td in np.arange(0,360,4):
    t=np.radians(td); r=np.arange(118,214,.5); v=s(gs,c[0]+r*np.cos(t),c[1]+r*np.sin(t)); d=np.gradient(v); i=np.argmax(d); out.append((td,r[i],c[0]+r[i]*np.cos(t),c[1]+r[i]*np.sin(t),d[i],v[max(0,i-6)],v[min(len(v)-1,i+6)]))
out=np.array(out); print(out)
np.save(D+'/outils/b_pneu_brut.npy',out)
