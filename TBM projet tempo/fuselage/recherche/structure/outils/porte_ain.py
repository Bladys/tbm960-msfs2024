import sys; sys.path.insert(0,sys.argv[1])
import numpy as np, pickle
from camera import *
from PIL import Image, ImageDraw
f,C,R,cx,cy,m=pickle.load(open(sys.argv[1]+"/ain.pkl","rb"))
c=Cam(2*cx,2*cy,m); c.f,c.C,c.R=f,C,R
xa=np.array([3.0,5.9,6.6,7.15,8.05,9.0,9.82,10.3]); fa=np.array([.96,.96,.93,.90,.763,.55,.36,.25])
def Y(z,x): return H(z)*np.interp(x,xa,fa)/.96
def section(x,z0=1.565,z1=.29,n=40): 
    z=np.linspace(z0,z1,n); return np.array([[Y(v,x),v] for v in z])
hy,hz=.35,1.565
def tourne(p,th):
    a=np.radians(th); dy,dz=p[0]-hy,p[1]-hz
    # rotation vers l'exterieur et le haut : (0,-1)->(1,0) pour 90 deg
    return hy+dy*np.cos(a)-dz*np.sin(a), hz+dy*np.sin(a)+dz*np.cos(a)
def contour(x,th,pro=0.):
    out=[]
    for p in section(x):
        # pro : decalage vers l'interieur (epaisseur de la porte)
        q=tourne((p[0]-pro*0.98,p[1]),th); out.append(c.proj((x,q[0],q[1])))
    return np.array(out)
obs=np.array([(1378,315),(1366,285),(1345,250),(1320,226),(1290,208),(1260,197),(1200,184),(1150,173),(1120,168),(1090,167)],float)
for x in (7.16,):
    for th in (80,85,90,95,100,105,110,115,120):
        k=contour(x,th); 
        dd=[np.min(np.hypot(*(k-o).T)) for o in obs]
        # distance signee approchee
        print(x,th,"moy",round(np.mean(dd),1),"max",round(max(dd),1),"levre",np.round(k[-1],0))
im=Image.open(sys.argv[2]).convert("RGB"); d=ImageDraw.Draw(im)
for th,col in ((90,(255,0,0)),(100,(0,255,0)),(110,(0,0,255)),(115,(255,0,255))):
    for x in (6.08,7.16): d.line([tuple(p) for p in contour(x,th)],fill=col,width=1)
for x in (6.08,7.16):
    d.line([tuple(c.proj((x,Y(z,x),z))) for z in np.linspace(.29,1.6,40)],fill=(255,255,0),width=1)
im.crop((900,60,1420,700)).resize((1560,1920),Image.LANCZOS).save(sys.argv[3])
