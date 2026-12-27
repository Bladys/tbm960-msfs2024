import sys; sys.path.insert(0,sys.argv[1])
import numpy as np, pickle
from camera import *
from scipy.optimize import least_squares, brentq
f,C,R,cx,cy,m=pickle.load(open(sys.argv[1]+"/ain.pkl","rb"))
c=Cam(2*cx,2*cy,m); c.f,c.C,c.R=f,C,R
xa=np.array([3.0,5.9,6.6,7.15,8.05,9.0,9.82,10.3]); fa=np.array([.96,.96,.93,.90,.763,.55,.36,.25])
def Y(z,x): return H(z)*np.interp(x,xa,fa)/.96
def dansplan(px,x):   # point de l'image dans le plan bras = x -> (y,z)
    s=least_squares(lambda q:c.proj((x,q[0],q[1]))-np.array(px,float),[.6,1.2]); return s.x
def plany(px,y):      # dans le plan y = constante -> (x,z)
    s=least_squares(lambda q:c.proj((q[0],y,q[1]))-np.array(px,float),[6.5,1.2]); return s.x
def planz(px,z):      # dans le plan z = constante -> (x,y)
    s=least_squares(lambda q:c.proj((q[0],q[1],z))-np.array(px,float),[6.5,.8]); return s.x
hy,hz=.35,1.565
def ouvre(p,th):
    a=np.radians(th); dy,dz=p[0]-hy,p[1]-hz
    return np.array([hy+dy*np.cos(a)-dz*np.sin(a), hz+dy*np.sin(a)+dz*np.cos(a)])
bas=(1259,352); haut=(1194,212); joint=(1222,273)
for x in (6.05,6.10,6.15):
    b=dansplan(bas,x); h=dansplan(haut,x); j=dansplan(joint,x)
    print(f"plan bras {x}: attache fuselage y={b[0]:.3f} z={b[1]:.3f} (peau y={Y(b[1],x):.3f}) ; attache porte y={h[0]:.3f} z={h[1]:.3f} ; longueur {np.hypot(*(h-b)):.3f} ; corps {np.hypot(*(j-b)):.3f} tige {np.hypot(*(h-j)):.3f}")
    for th in (100,104,108):
        q=ouvre(h,-th); s=np.hypot(q[0]-hy,q[1]-hz)
        print(f"   porte {th} deg : attache porte, porte fermee y={q[0]:.3f} z={q[1]:.3f} (peau y={Y(q[1],x):.3f}), rayon a la charniere {s:.3f} ; longueur fermee {np.hypot(*(q-b)):.3f}")
# deuxieme element, bord arriere
for x in (7.10,7.16):
    b=dansplan((1335,357),x); h=dansplan((1352,267),x)
    print("arriere plan",x,"bas",np.round(b,3),"haut",np.round(h,3),"long",round(float(np.hypot(*(h-b))),3)); 
    for th in (100,104,108): q=ouvre(h,-th); print("   ferme",th,np.round(q,3),"peau",round(float(Y(q[1],x)),3))
